# Lakshya Jain — Backend Weekly Progress

| Field | Value |
|---|---|
| Project | F-096 — AI Based Student Tech-Stack Recommendation with ERP Integration |
| Reporting date | 16 December 2026 |
| Reporting week | 14–20 December 2026 |
| Assigned role | Backend Development and System Integration |
| Branch | `lakshya` |

## Work completed

### 14–16 December 2026 update

- Audited the latest `lakshya` branch and confirmed the repository remote, Git identity, and branch tracking.
- Added consistent request-correlation IDs across normal responses, errors, and rate-limit responses.
- Added PDF header and DOCX ZIP-signature validation before forwarding resume bytes.
- Added duplicate normalization for profile skills/interests and resume-extracted skills.
- Fixed the backend's transitive `semver` advisory and verified a zero-vulnerability npm audit.
- Added focused Node.js regressions for correlation IDs and corrupted resume content.

- Added Express per-IP API and resume-upload rate limits, production secret/CORS validation, optional JWT issuer/audience checks, proxy-hop validation, and privacy-preserving request/error logging.
- Added `/api/health/live` and `/api/health/ready`. FastAPI now checks for the approved model artifact set at startup and returns explicit `503 MODEL_NOT_READY` responses instead of invoking predictor auto-training when artifacts are missing.
- Added backend and AI-service Dockerfiles, single-host Compose configuration, internal-only Mongo/FastAPI networking, a persistent Mongo volume, least-privilege app credentials, and safe Mongo backup/restore scripts.
- Added operations, environment, API, model-artifact, and recovery documentation. The follow-up below changes FastAPI from wildcard CORS to an exact-origin allowlist, disabled by default.
- Upgraded the backend Mongoose dependency; production dependency audit now reports zero vulnerabilities.
- Removed the report-only commit from unpublished history after review; no credentials or private student data were found in that report. A local safety branch preserves the original state. No teammate-owned frontend configuration or ERP data was changed/fabricated.

### Follow-up work and verification added on 16 December

This continuation adds only work completed after the earlier 16 December report:

- Classified all 14 previously observed Python failures individually. Eleven API tests had module-level clients that never ran FastAPI lifespan; their `503 MODEL_NOT_READY` response was correct while artifacts were unavailable. Three saved-model evaluation tests require the absent approved model bundle. Model-backed tests now use a lifespan-managed fixture and `model_integration` marker; they remain blocked, not passed.
- Added SHA-256 allowlisting before model deserialization and removed predictor auto-training. Earlier unprovenanced, ignored local model files are not tracked and were not used for current verification. The model owner must supply three matching files and out-of-band checksums.
- Bounded FastAPI resume reads to 5 MiB plus one sentinel byte; constrained extracted values and finite academic inputs; enforced DOCX archive limits/structure without extraction; normalized duplicate skills/interests; and closed wildcard FastAPI CORS by default.
- Forwarded validated request IDs to FastAPI and propagated client cancellation/upstream timeouts. Added backend CI for Node tests/audits, Python artifact-independent tests/audit, Compose validation, backend image build, and sensitive-file checks.
- Updated pypdf to 6.21.4 after the Python dependency audit found advisories in 6.20.1.
- Ran controlled synthetic loopback benchmarks for profile retrieval and mock-backed resume uploads; all 560 requests succeeded. Results are below. No measured bottleneck justified optimization.
- The complete 14-test failure-by-failure classification is included in the [backend progress report](../LAKSHYA_BACKEND_PROGRESS.md).

## Verification

| Check | Result |
|---|---|
| Backend automated tests | **15 passed, 0 failed, 0 skipped** |
| Python artifact-independent suite | **82 passed, 0 failed, 36 deselected**; model-dependent tests were collected but not executed |
| Model-dependent suite | **36 collected, not run** pending approved artifacts and checksums |
| Mock-based AI/API QA contracts | **23 passed, 0 failed**; overlaps the artifact-independent suite and is not added to its total |
| Model readiness and resume security regressions | Included in the 82 passing artifact-independent tests; no model binaries were deserialized |
| Live auth/profile isolation | Profile create/read `200`; another subject `404`; expired token `401` |
| Live upload validation | Unsupported `415`, oversized `413`, corrupted file `422` through Express; six concurrent synthetic PDFs returned `201` |
| Live service health/failures | Express liveness/Mongo health `200`; readiness `503` without the model; FastAPI/Mongo outage probes returned `503`; Mongo recovered after restart |
| Controlled synthetic performance | **560/560 succeeded** across profile GET and mocked resume upload at concurrency 5/10/25/50; measurements below; not a production or Mongo/AI capacity claim |
| Compose/static validation | Compose config, Python syntax, and `git diff --check` passed |
| Dependency audits | `npm audit --omit=dev`: **0 vulnerabilities**; `pip-audit`: **no known vulnerabilities** |
| Backend image build | **Passed** using `backend/` as build context |
| AI image build | **Blocked**: Docker DNS resolved, host PyPI access worked, but the Docker TLS handshake to `files.pythonhosted.org` timed out; no TLS bypass or untrusted mirror used |
| GitHub Actions | **Passed** all 13 quality steps on pushed commit `b91bbf6`; [hosted run](https://github.com/krish2904-lak/SKIT-IOT-2023-2027-096/actions/runs/49771801326). GitHub emitted an upstream Node.js 20 deprecation annotation for the action versions. |
| Frontend build | Vite bundle passed; full TypeScript build remains blocked by teammate-owned `frontend/tsconfig.app.json` excluding Node types |

Earlier live recommendation inference, SHAP inference, and ERP integration were not tested: no approved model artifacts or trusted ERP connector/record are available. Model readiness safely reports 503; no model was retrained and no ERP data was fabricated. Current full model-dependent execution is blocked, not skipped or passed.

### Synthetic benchmark detail

All tests used a local loopback Express process, synthetic profile data, and a mocked parser; they did not call MongoDB, real model inference, ERP, or production infrastructure. Each row represents a separate run. Average/P95 latency is milliseconds; throughput is requests/second.

| Endpoint | Concurrency | Requests | Success / failure | Average ms | P95 ms | Throughput |
|---|---:|---:|---:|---:|---:|---:|
| Authenticated profile GET | 5 | 100 | 100 / 0 | 9.43 | 30.85 | 478.41 |
| Authenticated profile GET | 10 | 100 | 100 / 0 | 11.66 | 22.74 | 835.28 |
| Authenticated profile GET | 25 | 100 | 100 / 0 | 24.01 | 81.82 | 950.18 |
| Authenticated profile GET | 50 | 100 | 100 / 0 | 38.09 | 62.74 | 1053.14 |
| Mock-backed resume upload | 5 | 40 | 40 / 0 | 13.17 | 28.36 | 370.54 |
| Mock-backed resume upload | 10 | 40 | 40 / 0 | 18.90 | 24.64 | 516.56 |
| Mock-backed resume upload | 25 | 40 | 40 / 0 | 39.40 | 41.31 | 490.10 |
| Mock-backed resume upload | 50 | 40 | 40 / 0 | 61.34 | 62.60 | 577.30 |

Across the sample, process RSS increased from 95.4 MiB to 157.4 MiB; observed CPU time was 1,136.9 ms user and 116.1 ms system. This is a local synthetic measurement, not an SLA or capacity guarantee.

## Remaining dependencies and next actions

1. **AI model owner:** provide matching approved `rf_tech_stack_model.joblib`, `preprocessor.joblib`, and `model_metadata.json` under `model/saved_models/`, with checksums, training/source commit, version, and compatible Python/scikit-learn/NumPy/joblib versions.
2. **ERP owner:** provide approved endpoint/version, authentication and permissions, trusted student lookup mapping, academic response schema, rate limits, sync/error contract, and secret-delivery process. Keep `POST /api/profile/erp` at 503 until authorized.
3. **Deployment owner:** provide target host, TLS/reverse-proxy topology, secret manager, package-registry access, backup retention/offsite target, and approved load targets. Compose is a validated local starting point, not production deployment evidence.
4. **Frontend maintainer:** approve adding `"node"` to `frontend/tsconfig.app.json`'s `compilerOptions.types`.
5. After dependencies arrive, run live recommendation/SHAP tests, full-stack deployment, automated live integration, scheduled backup/restore, and workload-scale testing.

### 16 December final integration-readiness follow-up

- Reviewed the six latest commits and refreshed remote branch information without merging teammate work. The exact remaining point arithmetic is **0.25 (Sprint 4 task position 13) + 2.00 (Sprint 5) + 1.00 (Sprint 6) = 3.25 points**. The repository has ordered score vectors but not the original Form-2 task titles, so exact names and per-position blocker mapping are explicitly left unresolved rather than invented. See the [progress audit](../LAKSHYA_BACKEND_PROGRESS.md).
- Fixed the checksum time-of-check/time-of-use flaw: production model, SHAP, and saved-model evaluation paths now verify the exact in-memory bytes they deserialize. Bundle validation enforces 48 ordered features, preprocessor agreement, class mapping, and required model metadata. SHAP no longer auto-trains a missing model. Added race, compatibility, fail-closed readiness, and no-auto-training regressions.
- Added an authenticated Express regression proving ERP refresh continues to return `503 SERVICE_UNAVAILABLE` with the shared request-ID error envelope.
- Investigated the earlier artifact incident without opening the local joblibs. Execution history shows they appeared during a model-dependent `pytest` run; the old SHAP fallback could train and then deserialize them, making this the probable source. The tracked metadata file has Git provenance. No external download or malicious activity was found in the records reviewed; this does not prove the wider environment was uncompromised.
- Reviewed the proposed ERP material on refreshed teammate refs: `origin/main`'s contract is explicitly **Proposed**; `origin/nishant` contains synthetic mock data, not a live approved connector. Current ERP refresh stays HTTP 503. The [backend handover](../docs/backend-handover.md) records the required owner approvals and acceptance checklist.
- Upgraded `actions/checkout`, `actions/setup-node`, and `actions/setup-python` to releases declaring the Node 24 runtime. Hosted run [49779037455](https://github.com/krish2904-lak/SKIT-IOT-2023-2027-096/actions/runs/49779037455) passed on the implementation commit; all steps succeeded and the Node.js 20 deprecation annotation did not recur.

| Final follow-up check | Result |
|---|---|
| Backend Node tests | **16 passed, 0 failed, 0 skipped** |
| Artifact-independent Python suite | **90 passed, 0 failed; 36 model-integration tests deselected** |
| Model-dependent suite | **36 collected; not run** because approved compatible artifacts/checksums are unavailable |
| Synthetic/mock QA selection | **23 passed**; overlaps the artifact-independent suite |
| Dependency audits | Node `npm audit --omit=dev`: **0 vulnerabilities**; `pip-audit`: **no known vulnerabilities** |
| Hosted Backend Quality workflow | **Passed** on `1e9d26cf6bb55030c4b3a4909528a555b6163622`; all 13 job steps passed, with no Node.js 20 deprecation annotation |
| Compose configuration | **Passed** with CI-style placeholder environment values |
| Backend Docker image | **Built successfully** |
| AI Docker image | **Not retried**; remains blocked by the previously established Docker TLS timeout to `files.pythonhosted.org` |
| Full-stack/live ERP/model deployment | **Not run**; external approvals and artifacts are unavailable |

The Python suite emitted one Starlette warning about the deprecated `httpx` integration in `TestClient`; no test failed.

## Progress score

Sprint 1–4 remains **99.0%** (25.75/26 task points). Overall assigned work across all six sprints moved from **86.6%** (35.5/41) to **92.1%** (37.75/41) based only on independent backend work implemented and verified here. This task-based score is not a production-readiness percentage. See [the detailed progress report](../LAKSHYA_BACKEND_PROGRESS.md).

## Commits and Git state

Implementation, test, CI, and initial report commits (pushed to `origin/lakshya`):

- `6aaf42b` — `fix(backend): harden service reliability and resume validation`
- `4fd2f27` — `test(backend): isolate model-dependent integration suite`
- `c9bdf27` — `ci(backend): automate backend quality verification`
- `b91bbf6` — `docs(backend): update December weekly progress`
- `c5bbc31` — `docs(backend): record hosted CI verification`

The earlier hosted workflow passed at `b91bbf6848131dfea6b8c25d5ee727a15d895c28`; the final readiness workflow passed at implementation commit `1e9d26cf6bb55030c4b3a4909528a555b6163622` ([run 49779037455](https://github.com/krish2904-lak/SKIT-IOT-2023-2027-096/actions/runs/49779037455)).

Final integration-readiness commits pushed to `origin/lakshya`:

- `f1ed6a3` — `fix(ai): verify model artifacts before loading`
- `5039e0c` — `test(backend): preserve unavailable ERP refresh contract`
- `7f760ac` — `ci(backend): use Node 24 compatible actions`
- `1e9d26c` — `docs(backend): finalize integration handover`

Earlier branch work already present before this continuation:

- `8a9838d` — `feat(backend): complete resume processing gateway`
- `b6d072f` — `feat(backend): harden service security and model readiness`
- `deca5e9` — `feat(ops): add local deployment and Mongo recovery tooling`
