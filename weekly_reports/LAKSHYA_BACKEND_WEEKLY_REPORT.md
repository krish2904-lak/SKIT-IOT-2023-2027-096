# Lakshya Jain — Backend Weekly Progress

| Field | Value |
|---|---|
| Project | F-096 — AI Based Student Tech-Stack Recommendation with ERP Integration |
| Reporting date | 16 December 2026 |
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
- Added operations, environment, API, model-artifact, and recovery documentation. FastAPI wildcard CORS remains unchanged because that service is AI-team-owned; a maintainer-ready restriction proposal is documented.
- Upgraded the backend Mongoose dependency; production dependency audit now reports zero vulnerabilities.
- Removed the report-only commit from unpublished history after review; no credentials or private student data were found in that report. A local safety branch preserves the original state. No teammate-owned frontend configuration or ERP data was changed/fabricated.

## Verification

| Check | Result |
|---|---|
| Backend automated tests | **14 passed, 0 failed, 0 skipped** (16 December 2026 rerun) |
| Python automated suite | **85 passed, 14 failed, 0 skipped**; 14 failures are model-artifact-dependent 503/evaluation cases because the two required joblib files are absent |
| AI readiness/resume/schema/preprocessing tests | **27 passed, 0 failed, 0 skipped**; one Starlette/httpx deprecation warning |
| Mock-based AI/API QA contracts | **23 passed, 0 failed, 0 skipped** |
| Total automated tests executed | **63 passed, 0 failed, 0 skipped** |
| Live auth/profile isolation | Profile create/read `200`; another subject `404`; expired token `401` |
| Live upload validation | Unsupported `415`, oversized `413`, corrupted file `422` through Express; six concurrent synthetic PDFs returned `201` |
| Live service health/failures | Express liveness/Mongo health `200`; readiness `503` without the model; FastAPI/Mongo outage probes returned `503`; Mongo recovered after restart |
| Upload load sample | Six concurrent requests; 200.9 ms batch time, 29.87 requests/s, median 187.4 ms, p95 193.5 ms. Small local sample only, not a capacity claim |
| Mongo backup/restore drill | One synthetic document restored and count-verified in a new database; overwrite attempt refused |
| Compose/static validation | Compose config, shell syntax, Node/Python syntax, and whitespace checks passed |
| Production dependency audit | `npm audit --prefix backend --omit=dev`: **0 vulnerabilities** |
| Container build/deployment | Backend image build passed. AI image build was blocked by a PyPI network timeout; full stack and production deployment are **not verified** |
| Frontend build | Vite bundle passed; full TypeScript build remains blocked by teammate-owned `frontend/tsconfig.app.json` excluding Node types |

Live recommendation inference, SHAP inference, and ERP integration were not tested: no approved model artifacts or trusted ERP connector/record are available. Model readiness safely reports 503; no model was retrained and no ERP data was fabricated. Synthetic records, the backup archive, temporary environment/override files, and the isolated Compose volume were removed after verification.

## Remaining dependencies and next actions

1. **AI model owner:** provide matching approved `rf_tech_stack_model.joblib`, `preprocessor.joblib`, and `model_metadata.json` under `model/saved_models/`, with checksums, training/source commit, version, and compatible Python/scikit-learn/NumPy/joblib versions.
2. **ERP owner:** provide approved endpoint/version, authentication and permissions, trusted student lookup mapping, academic response schema, rate limits, sync/error contract, and secret-delivery process. Keep `POST /api/profile/erp` at 503 until authorized.
3. **Deployment owner:** provide target host, TLS/reverse-proxy topology, secret manager, package-registry access, backup retention/offsite target, and approved load targets. Compose is a validated local starting point, not production deployment evidence.
4. **Frontend maintainer:** approve adding `"node"` to `frontend/tsconfig.app.json`'s `compilerOptions.types`.
5. After dependencies arrive, run live recommendation/SHAP tests, full-stack deployment, automated live integration, scheduled backup/restore, and workload-scale testing.

## Progress score

Sprint 1–4 remains **99.0%** (25.75/26 task points). Overall assigned work across all six sprints moved from **86.6%** (35.5/41) to **92.1%** (37.75/41) based only on independent backend work implemented and verified here. This task-based score is not a production-readiness percentage. See [the detailed progress report](../LAKSHYA_BACKEND_PROGRESS.md).

## Commits and Git state

- `8a9838d` — `feat(backend): complete resume processing gateway`
- `b6d072f` — `feat(backend): harden service security and model readiness`
- `deca5e9` — `feat(ops): add local deployment and Mongo recovery tooling`
- Report-only commit `8f95f34` was dropped from the unpublished branch; the original state is retained on local safety branch `safety/lakshya-pre-devintel-cleanup-20261203`.
- The rewritten branch is based on `origin/lakshya` and has not been pushed.
