# Backend Operations and Recovery

## Local Compose stack

Prerequisites: Docker Engine with Compose v2. From the repository root:

```bash
cp deploy/.env.example deploy/.env
openssl rand -hex 32
```

Replace every `REPLACE_WITH_HEX_SECRET` value in `deploy/.env` with a separate generated value. Set `CORS_ORIGINS` to the exact browser origins and configure identity-provider claims if known. The example is not production-ready until all placeholder values are replaced.

Validate the rendered configuration and start the services:

```bash
docker compose --env-file deploy/.env config --quiet
docker compose --env-file deploy/.env up --build -d
docker compose --env-file deploy/.env ps
```

The Node API is published only on `127.0.0.1:${BACKEND_HOST_PORT}` for a local reverse proxy or development client. MongoDB has no host port, uses authentication, creates a separate `readWrite`-only application user, and stores data in the persistent `mongo-data` volume. FastAPI has no host port and is available to Express only on the Compose network as `http://ai-service:8000`. Model artifacts are mounted read-only from `model/saved_models`; they are not copied into the image.

`GET /api/health/live` checks only Express process liveness. `GET /api/health/ready` checks MongoDB and FastAPI's `/ready` endpoint. Because the approved model files are currently absent, the AI container is expected to be unhealthy and application readiness to return `503`; this is an expected blocked state, not a successful recommendation deployment. The Express container can still start so resume parsing can be exercised.

The service expects these matching artifacts under `model/saved_models/`: `rf_tech_stack_model.joblib` (the joblib dictionary containing `model`, `classes`, and `feature_names`), `preprocessor.joblib`, and same-run `model_metadata.json`. The currently recorded model version is `1.0.0-rf`; no owner-approved bundle is tracked in this branch. All three files and matching, owner-supplied SHA-256 values are required before the service deserializes model files or `/ready` reports ready. Configure `MODEL_ARTIFACT_SHA256`, `PREPROCESSOR_ARTIFACT_SHA256`, and `MODEL_METADATA_SHA256` from the model owner's approved release record. Never derive approval from hashes of unverified local files.

The loader verifies each artifact's checksum over the exact in-memory bytes subsequently passed to `joblib`; replacing a path after verification cannot change the bytes being deserialized. It also requires a compatible 48-feature schema, exact preprocessor feature ordering, and matching model/metadata classes. Missing, mismatched, or incompatible artifacts fail closed. Model loading and SHAP initialization do not train models automatically.

The repo-wide Python tests distinguish model integration tests with `model_integration`. Run artifact-independent tests with:

```bash
pytest -q -m "not model_integration"
```

Run the model-dependent suite only after the owner-approved artifacts, provenance, compatibility details, and out-of-band checksums have been verified:

```bash
pytest -q -m model_integration
```

The FastAPI service returns `503 MODEL_NOT_READY` for missing or unverified artifacts. Training is an explicit model-owner operation; application startup, predictor construction, explainers, and saved-model evaluation do not train models.

DOCX uploads are inspected without extracting files to disk. The parser enforces archive member-count, per-member and aggregate expanded-size, and compression-ratio bounds, and requires the standard document parts. PDF input must have a header and a trailing EOF marker, and pypdf parses the actual structure. Resume uploads remain capped at 5 MiB.

To follow service logs without enabling request-body logging:

```bash
docker compose --env-file deploy/.env logs --tail=100 backend ai-service mongo
```

Production deployment still requires a secret manager, an approved external TLS/reverse-proxy configuration, exact frontend origins, a trusted JWT issuer/audience contract, the approved model bundle, ERP integration, and a shared rate-limit store if horizontally scaled. The included Compose file is a secure local/single-host starting point, not proof of a production deployment.

### Validation status (3 December 2026)

- `docker compose config --quiet` and the backend image build passed.
- The AI-service image build could not complete because pip timed out reaching PyPI. The complete Compose stack was not deployed; production readiness is not established.
- Live probes used isolated MongoDB, Express, and FastAPI processes. Express liveness/Mongo health returned `200`; readiness returned `503` while approved model artifacts were missing. Stopping FastAPI or MongoDB produced `503` from the corresponding readiness/health probe.
- A six-request synthetic concurrent resume sample returned six `201` responses (200.9 ms batch time; 29.87 requests/s; median 187.4 ms; p95 193.5 ms). This is a small local smoke test, not a capacity or SLA result.

### Validation status (16 December 2026)

- Artifact-independent Python suite: 82 passed; 36 model integration tests are separately marked and were not run because no owner-approved artifact provenance/checksum set is available. The branch does not track model binaries; ignored local files without provenance were not used.
- Backend suite: 15 passed; Node and Python dependency audits reported zero known vulnerabilities after updating pypdf to 6.21.4.
- Backend Docker image build and Compose config validation passed. The AI image build could not complete: host PyPI and package CDN requests succeeded and Docker DNS resolved, but the Docker TLS handshake to `files.pythonhosted.org` timed out. Dependency pins installed successfully on the host; no TLS bypass or alternate mirror was used.
- Synthetic, mock-backed local benchmark results are recorded in the weekly report; these do not represent MongoDB, real AI inference, ERP, or production performance.
- FastAPI CORS is disabled by default; direct browser access requires an exact-origin `AI_CORS_ORIGINS` allowlist. Express-to-FastAPI server-side calls do not require CORS.
- The hosted backend quality workflow passed on implementation commit `1e9d26cf6bb55030c4b3a4909528a555b6163622` ([run 49779037455](https://github.com/krish2904-lak/SKIT-IOT-2023-2027-096/actions/runs/49779037455)); all steps passed, including Node/Python audits, artifact-independent tests, Compose validation, backend image build, and the sensitive-file check. The Node 24 action upgrade produced no Node.js 20 deprecation annotation.
- Final readiness follow-up: **90 artifact-independent Python tests passed**, **36 model-dependent tests were collected but not run**, and **16 backend Node tests passed**, including a regression that keeps ERP refresh at 503 with the common error envelope. The synthetic/mock QA selection passed 23 tests and overlaps the Python total. Python dependency audit and Compose validation passed; the backend image built locally.
- Model loading now verifies and deserializes the same in-memory artifact bytes and checks class, feature-order, preprocessor, and metadata compatibility. The unapproved local joblib files were not accessed by these tests. The AI image remains blocked by the previously observed Docker TLS timeout.

## MongoDB backup

The backup script uses `mongodump` inside the authenticated Mongo container. It writes a compressed archive in a mode-`0700` directory and mode-`0600` file. Archives contain sensitive student records; store them on encrypted storage, restrict access, set retention, and encrypt before off-host transfer.

```bash
BACKUP_DIR=/secure/local/path/backups scripts/mongodb-backup.sh
```

The script requires a running Compose Mongo service and `deploy/.env` (override its path with `COMPOSE_ENV_FILE`). It creates a new archive, refuses to overwrite a name collision, and never drops or modifies a database. The selected backup directory must have mode `0700`; the script refuses to relax permissions on an existing directory.

## Safe restore drill

Restore always targets a **new** database whose name begins `f096_restore_`. The script rejects any existing target database and does not use `--drop`.

```bash
scripts/mongodb-restore.sh \
  /secure/local/path/backups/<archive>.archive.gz \
  f096_stack_recommendation \
  f096_restore_drill_20261203
```

Verify collection/document counts in the restored database with authenticated `mongosh` before changing any application configuration. Keep the original database untouched. Remove only the specific isolated restore database after its contents have been verified and the drill is complete; do not run cleanup against production.

An isolated development drill on 3 December 2026 backed up one synthetic record, restored and count-verified it in `f096_restore_drill_20261203`, and confirmed a second restore refuses to overwrite the existing target. No production database was involved; the disposable databases, archive, and Compose volume were removed after verification.

## Environment variables

| Variable | Purpose | Production guidance |
|---|---|---|
| `MONGO_ROOT_USERNAME`, `MONGO_ROOT_PASSWORD` | MongoDB administrative account used only by initialization/backup operations | Unique secret-manager values; not passed to the backend container. |
| `MONGO_DATABASE` | Application database name | Use a dedicated F-096 database. |
| `MONGO_APP_USERNAME`, `MONGO_APP_PASSWORD` | Backend MongoDB application account | Restricted to `readWrite` on `MONGO_DATABASE`; password must be 64+ hexadecimal characters for safe URI interpolation. |
| `JWT_SECRET` | HS256 verification secret | At least 32 UTF-8 bytes and identical to the trusted issuer configuration; provide through a secret manager. |
| `JWT_ISSUER`, `JWT_AUDIENCE` | Optional external token claim constraints | Set only to values confirmed by the identity-provider owner. |
| `CORS_ORIGINS` | Exact comma-separated Express browser origins | Required in production; never use `*`. |
| `AI_CORS_ORIGINS` | Optional exact FastAPI browser origins | Defaults to no browser origins; only configure if direct browser access is approved. |
| `AI_SERVICE_URL` | FastAPI URL used by Express | Compose uses internal DNS; do not publish FastAPI to the host. |
| `AI_SERVICE_TIMEOUT_MS`, `READINESS_TIMEOUT_MS` | Upstream request and readiness time limits | Tune against measured service latency; current defaults are 10 s and 2 s. |
| `API_RATE_LIMIT_WINDOW_MS`, `API_RATE_LIMIT_MAX`, `RESUME_RATE_LIMIT_MAX` | In-memory API/upload limits | Current defaults: 15 min, 120 requests, 10 uploads. Per-process only. |
| `TRUST_PROXY_HOPS` | Number of known reverse-proxy hops | Default 0. Set only to the exact topology; broad trust can permit spoofed client IPs. |
| `LLM_API_KEY`, `LLM_MODEL_NAME`, `LLM_BASE_URL` | Optional resume extraction provider | Secret-manager value if enabled; do not log or commit. Deterministic parser fallback is available. |

## AI-service CORS

FastAPI CORS is disabled unless `AI_CORS_ORIGINS` contains exact HTTP(S) origins. Invalid paths, credentials, query strings, and fragments are rejected at startup; credentials are not allowed. Compose does not publish FastAPI, and normal browser traffic should use Express instead.

No live ERP, external identity provider, or production hosting environment was contacted for this operations work.
