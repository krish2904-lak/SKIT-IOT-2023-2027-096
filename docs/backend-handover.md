# F-096 Backend Handover

**Owner:** Lakshya Jain
**Branch:** `lakshya`
**Updated:** 16 December 2026

## Architecture

React sends authenticated REST requests to the Node.js/Express gateway. Express validates the external HS256 token, scopes profile and history data to its subject, stores profile/resume/recommendation metadata in MongoDB, and calls FastAPI over the internal service network. FastAPI parses PDF/DOCX resumes and provides Random Forest recommendations and SHAP explanations when an approved model bundle is installed. Raw resume bytes are processed in memory and are not persisted.

See [backend architecture](backend-architecture.md), the [implemented API contract](API_CONTRACT.md), and [operations and recovery](backend-operations.md) for detailed behavior.

## API inventory

The browser-facing API is Express:

| Area | Routes |
|---|---|
| Health | `GET /api/health`, `/api/health/live`, `/api/health/ready` |
| Profile | `GET/PUT /api/profile`, `POST /api/profile/resume`, `POST /api/profile/erp` |
| Recommendations | `POST /api/recommendations`, `GET /api/recommendations`, `GET /api/recommendations/:id`, `GET /api/recommendations/:id/explanation`, `GET /api/recommendations/:id/roadmap` |
| History | `GET /api/history` |

Protected student routes require an externally issued bearer token. `POST /api/profile/erp` intentionally returns `503 SERVICE_UNAVAILABLE` until an approved live connector and access contract are available.

FastAPI is internal-only: `GET /health`, `GET /ready`, `GET /api/v1/model-info`, `GET /api/v1/tech-stacks`, `POST /api/v1/resume/parse`, `POST /api/v1/recommend`, and the `/api/v1/explain*` endpoints. Model-dependent routes return `503 MODEL_NOT_READY` until verified artifacts load.

## Service dependencies

- Node.js 20.19+ and Express; the hosted quality workflow currently uses Node.js 22.
- MongoDB 7 with separate administrative and least-privilege application credentials.
- Python 3.14 and the pinned dependencies in the root `requirements.txt`.
- FastAPI, scikit-learn, SHAP, and the owner-approved Random Forest model bundle for live inference.
- An external identity provider issuing compatible HS256 bearer tokens.
- Institutional ERP endpoint, authorization, and student-identity mapping are not currently available.

## Setup and configuration

From the repository root, copy `deploy/.env.example` to `deploy/.env`, provide distinct deployment secrets through an approved secret manager, and set exact browser origins. Do not commit `.env` or paste secret values into reports.

```bash
cp deploy/.env.example deploy/.env
docker compose --env-file deploy/.env config --quiet
docker compose --env-file deploy/.env up --build -d
docker compose --env-file deploy/.env ps
```

Required deployment variables include `MONGO_ROOT_USERNAME`, `MONGO_ROOT_PASSWORD`, `MONGO_DATABASE`, `MONGO_APP_USERNAME`, `MONGO_APP_PASSWORD`, `JWT_SECRET`, `CORS_ORIGINS`, and `AI_SERVICE_URL`. Configure `JWT_ISSUER` and `JWT_AUDIENCE` only from the identity-provider contract. Optional/tunable variables are `AI_CORS_ORIGINS`, `AI_SERVICE_TIMEOUT_MS`, `READINESS_TIMEOUT_MS`, `API_RATE_LIMIT_WINDOW_MS`, `API_RATE_LIMIT_MAX`, `RESUME_RATE_LIMIT_MAX`, `TRUST_PROXY_HOPS`, `LLM_API_KEY`, `LLM_MODEL_NAME`, and `LLM_BASE_URL`. Model verification additionally requires `MODEL_ARTIFACT_SHA256`, `PREPROCESSOR_ARTIFACT_SHA256`, and `MODEL_METADATA_SHA256`.

The Express API can also be run locally from `backend/` with `npm ci` and `npm run dev`. The FastAPI development command and safe local Compose topology are documented in [backend operations](backend-operations.md).

## Approved model installation

Do not use the untracked local joblib files found during the earlier test run. The AI/model owner must provide, through an approved release channel:

1. `rf_tech_stack_model.joblib`, `preprocessor.joblib`, and same-run `model_metadata.json`.
2. Release/version information, source commit, compatible Python/scikit-learn/NumPy/joblib versions, and provenance.
3. The three SHA-256 values through an independent trusted release record, separate from the artifact files.

Install the matching files under `model/saved_models/` and supply the release-record checksums through deployment configuration. Never compute checksums from an unverified local bundle and treat them as approval. The loader hashes the exact in-memory bytes it deserializes and rejects bundles unless metadata, class ordering, the preprocessor, and all 48 ordered features agree. A missing or invalid bundle must keep readiness and recommendations at `503`; training is a separate explicit model-owner action.

## ERP integration requirements

The current Express ERP refresh endpoint remains at `503`. The `origin/main` API document is labeled **Proposed**, not approved. `origin/nishant` contains a `MockERPAdapter` that returns explicitly synthetic records; it is not an institutional connector and has not been merged. The current Mongoose ERP record shape is broadly aligned with the proposed snapshot fields, but a schema match does not establish a usable or authorized integration.

Before implementation, obtain approval for the ERP API/version, authentication and least-privilege permissions, trusted external-student-ID mapping, field meanings/scales, course-code mapping, pagination/sync semantics, rate limits, timeout/retry/error behavior, privacy/retention rules, sandbox fixtures, and secret-delivery process. Then contract-test the approved response and keep browser-supplied academic values untrusted.

## Tests and audits

```bash
cd backend && npm ci && npm test
cd ..
pytest -q -m "not model_integration"
npm --prefix backend audit --omit=dev
pip-audit -r requirements.txt -r requirements-dev.txt
docker compose -f compose.yaml config -q
```

The model-dependent suite is separate and must only be run after artifact approval, checksum configuration, and compatibility review:

```bash
pytest -q -m model_integration
```

That selection contains 36 tests. It was not run for this handover because no approved bundle is available. Tests using mocks are not evidence of live ERP, model, or production integration.

## Deployment, backup, and recovery

The Compose file is a local/single-host starting point, not evidence of production deployment. Compose validation and the backend image have passed previously. The AI image build is blocked by a Docker TLS timeout to `files.pythonhosted.org`; TLS verification was not weakened. No full-stack production deployment is claimed.

Use [`scripts/mongodb-backup.sh`](../scripts/mongodb-backup.sh) to create a restricted archive in an encrypted, access-controlled location. Use [`scripts/mongodb-restore.sh`](../scripts/mongodb-restore.sh) only with a new `f096_restore_` target; the script refuses overwrite and does not drop data. Detailed commands and safe-drill requirements are in [backend operations](backend-operations.md). Production still needs an approved backup schedule, retention, off-site protection, and tested recovery objectives.

## Known limitations and acceptance checklist

- [ ] AI owner supplies provenance, three trusted checksums, and compatible model/preprocessor/metadata.
- [ ] Validate the exact 48-feature schema/order, class mapping, prediction response, recommendation ranking, and SHAP response with approved artifacts.
- [ ] Run all 36 model-dependent tests and the Express-to-FastAPI model integration checks.
- [ ] ERP owner approves the contract, access, identity mapping, and synthetic contract fixtures; implement and verify the connector before changing the current `503`.
- [ ] Resolve Docker package-CDN TLS connectivity without disabling verification, then build and deploy the complete stack in an authorized environment.
- [ ] Verify external identity-provider claims, production secrets, health/recovery behavior, backup schedule, and deployment monitoring.
- [ ] Keep live ERP, live inference, and production deployment results clearly distinguished from mocked/local checks.

Local ignored joblib files appeared during an earlier model-dependent test run. The old SHAP fallback could train and then deserialize a missing model, making that the probable source; the event history does not log the exact writer. Their hashes are not approval; do not load, promote, or distribute them. The event history does not prove that the wider environment was uncompromised.
