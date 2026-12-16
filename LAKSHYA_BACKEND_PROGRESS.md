# Lakshya Jain — F-096 Backend Progress Report

| Field | Value |
|---|---|
| Project | AI Based Student Tech-Stack Recommendation with ERP Integration |
| Project ID | F-096 |
| Role | Backend Development and System Integration |
| Audit date | 16 December 2026 |
| Branch | `lakshya` |
| Repository | `krish2904-lak/SKIT-IOT-2023-2027-096` |

## Executive summary

## 14–16 December 2026 verification and hardening

The repository was audited on `lakshya` against `origin/lakshya`; the working tree was clean at the start of the continuation. Work was not merged from `main` or teammate branches.

- Added a consistent `X-Request-Id` and request-correlation error/rate-limit behavior.
- Added PDF/DOCX magic-byte validation and the 5 MB buffer-size guard.
- Deduplicated profile skills/interests and resume-extracted skills by normalized name.
- Added a PDF/DOCX corrupted-document regression case and request-ID coverage.
- Removed the backend `semver` advisory by updating the lockfile; `npm audit` now reports zero vulnerabilities.
- Current backend test result: **16 passed, 0 failed**.
- Current artifact-independent Python test result: **90 passed, 36 model-integration tests deselected**. The model-dependent suite is not run until the model owner supplies verifiable approved artifacts and out-of-band checksums.
- Docker: backend image built successfully. Docker Compose placeholder-secret validation passed. AI image build was attempted but stopped after repeated PyPI HTTPS timeouts.
- The required AI artifacts `rf_tech_stack_model.joblib` and `preprocessor.joblib` remain absent. ERP sandbox credentials and a trusted live connector remain unavailable.

The initial 14 Python failures were individually classified in the continuation addendum below. Eleven were model API tests whose module-level `TestClient` did not enter FastAPI lifespan; the model-dependent cases are now collected separately with a context-managed client. Three saved-model evaluation tests require the absent, owner-approved artifact set. An earlier diagnostic run encountered ignored local model files without provenance; those files are not tracked or approved and are not used in current verification.

The Express gateway, authenticated profile APIs, MongoDB models, FastAPI recommendation adapter, frontend API client, and resume upload route were already present on `lakshya`. The main Sprint 4 integration gaps were that the gateway did not send the saved manual profile to FastAPI, discarded the 48-feature map, and recommendation input allowed conflicting resume skills/counts to override or duplicate manual data.

The prior implementation session completed those gateway changes, added request/response validation and focused tests, and updated the API, setup, and architecture documentation. This session added backend security hardening, fail-closed model readiness, Docker/Compose deployment configuration, and MongoDB backup/restore tooling. It also verified live auth/profile isolation, resume upload validation, Mongo/FastAPI outage handling, backup/restore, and a small concurrent-upload sample. The branch-local FastAPI contract is `POST /api/v1/resume/parse` plus `POST /api/v1/recommend?explain=true`; no branch-local `/api/v1/resume/extract` or `/api/v1/recommend/from-resume` route was found. No teammate changes were merged.

**Completion scores**

- **Assigned work through the active Sprint 4:** **99.0%** (25.75/26 task points), unchanged.
- **All six Form-2 sprints, including future Sprint 5–6 work:** **92.1%** (37.75/41 task points), up from **86.6%** (35.5/41) after completing and verifying independent security, operations, and deployment-configuration tasks.
- This is task completion, not production readiness. Live model inference/SHAP, ERP integration, production hosting, and production backup scheduling remain blocked or unverified.

These are Form-2 task-completion scores, not an estimate of test coverage or production readiness. See the scoring method below.

## Scoring method

The 41 explicit Form-2 bullet responsibilities are equally weighted. Each task receives:

- **1.00** — implemented and verified by a relevant test or documented architecture contract.
- **0.75** — implemented, but not verified against a live external service.
- **0.50** — partial implementation or mock-only verification of a broader integration.
- **0.00** — not implemented or blocked by an unavailable external dependency.

The historical baseline is the score before the prior implementation session; the previous score was 35.5/41. This session only awards points for backend-owned work that was implemented and exercised. Partial credit remains for mocked or blocked integration tasks; no credit is awarded for the unavailable ERP or model artifacts. Per-sprint percent is earned points divided by assigned bullets. The overall score includes future Sprint 5–6 tasks and is not a production-readiness percentage.

| Sprint | Assigned bullet tasks | Per-task points: historical baseline → previous report → current (Form-2 order) | Historical | Current | Current % | Summary |
|---|---:|---|---:|---:|---:|---|
| 1 — Architecture | 4 | `1, 1, 1, 1` → same → same | 4.00/4 | 4.00/4 | 100% | Architecture and communication boundaries documented; updated to match deployed code. |
| 2 — Data processing | 4 | `.75 × 4` → `1 × 4` → same | 3.00/4 | 4.00/4 | 100% | Profile validation and model mapping are in place; resume parser receives trusted manual/ERP inputs. |
| 3 — Model API | 5 | `.75 × 5` → `1 × 5` → same | 3.75/5 | 5.00/5 | 100% | Gateway adapter and error mapping are tested; live model inference remains blocked by missing artifact/ERP. |
| 4 — Resume integration | 13 | `.75, .75, .75, .75, .75, .5, .25, .5, .75, .5, .75, .75, .5` → `1 × 12, .75` → same | 8.25/13 | 12.75/13 | 98.1% | Resume upload/parser path is live-tested; recommendation/SHAP with trusted ERP remains unverified. |
| 5 — Express/FastAPI/Mongo integration | 8 | `.75, .75, .75, .75, 0, .75, .75, .5` → same → `.75, 1, .75, .75, 0, 1, 1, .75` | 5.00/8 | 6.00/8 | 75.0% | Live service communication, database outage handling, API errors, and production configuration verified; ERP/model/browser integration remain. |
| 6 — Testing/deployment | 7 | `.75, .5, .5, .5, .5, 0, .75` → `1, .5, .5, .75, 1, 0, 1` → `1, 1, 1, .5, 1, .5, 1` | 3.50/7 | 6.00/7 | 85.7% | Backend/AI tests, Mongo recovery drill, outage checks, deployment config, and docs completed; live inference and production deployment remain. |
| **Total** | **41** |  | **27.50/41** | **37.75/41** | **92.1%** | **Sprint 1–4 remains 99.0%; Sprint 5–6 increased based on verified work.** |

Sprint 4's 0.25-point remainder reflects unverified AI recommendation/SHAP behavior with a real resume and trusted ERP record. The local Compose configuration and recovery scripts are implemented and tested, but no production deployment occurred. Live ERP integration and model-backed recommendation remain unavailable; the 92.1% score does not imply these blockers are resolved.

### Remaining 3.25-point audit (16 December 2026)

The 41-point table preserves ordered per-sprint score vectors, but this repository does not contain Lakshya's original Form-2 task text or a mapping from each vector position to its full acceptance-criterion title. The available score positions and residuals are exact; naming them as original Form-2 criteria would be unsupported. `REPO_CONTEXT.md` describes a different teammate's frontend role and is not used as Lakshya's task source.

| Sprint/task position (Form-2 order) | Current score | Remaining | Available criterion description and dependency |
|---|---:|---:|---|
| Sprint 4, task 13 | 0.75/1 | 0.25 | Existing report ties the residual to real-resume recommendation/SHAP verification with trusted ERP data. **Blocked by approved model artifacts and ERP access.** |
| Sprint 5, tasks 1, 3, 4, and 8 | 0.75/1 each | 1.00 total | The report describes these only as partial Express/FastAPI, model, ERP, and browser integration work; it does not preserve per-position titles. Remaining portions are **externally blocked across model artifacts, ERP access, and frontend/teammate approval**; exact blocker-to-position assignment cannot be recovered from this matrix. |
| Sprint 5, task 5 | 0/1 | 1.00 | The position has no criterion title in the repository. The sprint narrative separately identifies the unavailable ERP connector as a blocker, but the available evidence does **not** prove that this zero-scored position is that criterion. **Requires the original Form-2 source to classify exactly; known sprint blockers include ERP access/approval.** |
| Sprint 6, tasks 4 and 6 | 0.5/1 each | 1.00 total | The sprint narrative identifies live model integration and production deployment as remaining, so the known dependencies are **AI artifacts and deployment infrastructure/authorization**. The source does not map these themes to the two positions individually. |
| **Total** |  | **3.25** | **No independently implementable residual was identified from the available scoring evidence.** |

The proposed contract on `origin/main` is explicitly marked **Proposed**. The separate `origin/nishant` ERP adapter returns synthetic mock data and is not a live/approved connector. Neither branch was merged or modified. The current Mongo ERP snapshot schema is broadly aligned with the proposal, but the live route contract and authorized data flow remain unverified. Obtain the original Form-2 task list before reporting criterion titles or assigning point positions to individual blockers.

### Final integration-readiness review (16 December 2026)

- Reviewed the six latest `lakshya` commits. The security review found one high-confidence checksum time-of-check/time-of-use issue: verification closed the artifact file before `joblib.load` reopened its path. All production/explainability/saved-model evaluation loaders now verify the exact in-memory bytes they deserialize. Bundle startup also rejects incompatible metadata, class mapping, preprocessor behavior, feature ordering, or feature count. The SHAP explainer no longer auto-trains on a missing model.
- The prior execution records show a full `pytest -q` run during which the ignored joblib files appeared. The then-current `ShapExplainer` fallback called `train_model` when the model was missing and then deserialized the result. This is the probable source of the local RF/preprocessor files; the exact file writer is not separately logged. `model_metadata.json` is Git-tracked. No evidence of an external artifact download or malicious activity was found in the reviewed records, but this is not proof that the wider environment was uncompromised. Do not load, promote, or distribute the local joblibs.
- The refreshed teammate ERP proposal remains unapproved; the `origin/nishant` adapter is explicitly mock-backed. Current `/api/profile/erp` remains `503`; no live connector or synthetic production data was added.
- GitHub Actions were advanced to upstream action releases that declare the Node 24 runtime (`checkout@v7`, `setup-node@v7`, `setup-python@v7`) to address the previous Node 20 deprecation annotation. Hosted run [49779037455](https://github.com/krish2904-lak/SKIT-IOT-2023-2027-096/actions/runs/49779037455) passed on implementation commit `1e9d26cf6bb55030c4b3a4909528a555b6163622`; its logs contain no Node 20 deprecation annotation.
- Added a concise [backend handover](docs/backend-handover.md) and documented verified-byte loading and bundle compatibility in the operations guide. Completion remains **92.1% (37.75/41)**; this security fix and handover do not resolve the external model, ERP, or production deployment criteria.

## Backend module status

| Backend module | Status | Evidence | Remaining work | Priority |
|---|---|---|---|---|
| Architecture and folder structure | Completed | `backend/src/{config,controllers,middleware,models,routes,services}`; updated `docs/backend-architecture.md` | Keep architecture and service contracts synchronized as ERP is added. | P2 |
| Express API routing | Implemented and live-tested | Route files under `backend/src/routes/`; live `/api/health/live` and `/api/health` returned 200; `/api/health/ready` returned 503 when FastAPI/model was unavailable. | Automated coverage for every read/detail route. | P1 |
| MongoDB configuration and connectivity | Implemented; isolated live-tested | MongoDB 7 app-user connection, profile/resume persistence, controlled outage (`/api/health` 503), restart/recovery, and backup/restore drill verified. | Repeat integration checks in CI and define production backup retention/offsite storage. | P1 |
| Models and relationships | Partially completed | Mongoose models for profiles, ERP records, resumes, recommendations; profile-scoped reads. | Live persistence verification and approved ERP mapping. | P1 |
| Database migrations | Not applicable to current implementation | Mongoose schemas/indexes are used; no migration framework/files were found. | Add versioned migration tooling only if schema evolution requires it. | P3 |
| Registration/password hashing | Not applicable to current auth boundary | No local account/password routes; external token issuer is expected. | Integrate the approved identity provider if standalone registration is required. | P1 |
| JWT authentication/authorization | Implemented; provider integration pending | `backend/src/middleware/authenticate.js`; live expired token returned 401, caller profile returned 200, and another subject could not read it (404). Optional `iss`/`aud` checks are configurable. | Obtain approved issuer/audience and verify against real issuer tokens. | P1 |
| Recommendation engine/LLM/vector database | Existing model gateway implemented; model owned by AI team | Express adapter calls FastAPI; AI service owns Random Forest/SHAP/resume parsing. No vector database is part of this design. | Provision approved model artifact; do not retrain/replace without model-owner approval. | P0 |
| Resume processing | Live integration-tested | `parseResume`, `uploadResume`; PDF upload traversed Express → FastAPI → Mongo. Unsupported, oversized, and corrupt uploads returned 415, 413, and 422; six concurrent synthetic uploads succeeded. | Model-backed recommendation remains blocked; run representative concurrency tests against agreed workload targets. | P1 |
| Request validation and error handling | Implemented and tested for changed paths | `validateProfileBody`, `parseResume`, `errorHandler`; validation, timeout, malformed-response tests pass. | Expand DB and all-route failure tests. | P2 |
| Logging and monitoring | Partially hardened | Morgan omits URL paths/query, client IP, headers, and bodies; server errors log request ID/status/error type only. | Add metrics, tracing, alerts, retention policy, and review parser/library logs. | P2 |
| Environment configuration | Implemented and validated | `backend/src/config/env.js`, `backend/.env.example`, `deploy/.env.example`; production requires a strong JWT secret and exact CORS origins, validates URLs and numeric limits. | Populate approved secret-manager values and issuer claims. | P1 |
| API documentation/Swagger | Partial | Express routes documented in `docs/API_CONTRACT.md`; FastAPI provides OpenAPI docs. | Add Express OpenAPI if required by frontend/institution. | P2 |
| Automated testing | Implemented; selected tests pass | Backend suite 13/13; selected no-model AI/readiness/resume suite 27/27. | Add repeatable live integration tests and run approved-model inference suite when artifact arrives. | P1 |
| Docker/deployment | Configuration implemented; deployment unverified | `backend/Dockerfile`, `ai-service/Dockerfile`, `compose.yaml`; Compose config validation and backend image build passed. Full AI image build was blocked by PyPI timeout; no full stack deployment claimed. | Obtain reliable package registry access, build/run full stack, and select production hosting/TLS/secrets. | P2 |
| Backup/recovery | Implemented and isolated-drill tested | `scripts/mongodb-backup.sh`, `scripts/mongodb-restore.sh`; compressed backup restored into a new database, counts matched, overwrite was refused. | Configure encrypted off-host storage, retention, scheduled backups, and production restore rehearsal. | P2 |
| Performance/scalability | Smoke load only | Six concurrent synthetic resume uploads all returned 201; 200.9 ms batch wall time, 29.87 requests/s, median 187.4 ms, p95 193.5 ms on this local setup. | Define target workload and run larger repeatable tests with resource utilization and error-rate thresholds. | P3 |
| Production readiness | Blocked | Approved model, ERP, real identity issuer, production deployment/secrets, off-host recovery, and production load acceptance remain. | Resolve external dependencies and complete release acceptance checks. | P0 |

## Sprint-by-sprint audit

### Sprint 1 — Backend architecture planning

**Status: Completed (100%, 4/4).**

- Backend architecture and initial API setup were committed in Lakshya-authored commit `222bec6b4b60a0fb8600b781fa024f45f09b7ddc`.
- The prior architecture document was stale (it described authentication as future work and showed a separate resume service). It now reflects the Express gateway, MongoDB, FastAPI recommendation/resume contracts, authentication boundary, and privacy flow: [docs/backend-architecture.md](docs/backend-architecture.md).
- Current route mounting is in [backend/src/app.js](backend/src/app.js); service configuration is in [backend/src/config/env.js](backend/src/config/env.js).

### Sprint 2 — Backend data processing setup

**Status: Completed (100%, 4/4).**

- [validateProfileBody](backend/src/controllers/profile.controller.js#L83) bounds and normalizes editable profile skills, interests, and preferences and assigns trusted provenance server-side.
- [buildModelRequest](backend/src/services/recommendation.service.js#L36) maps trusted ERP subject values into the supported academic fields and prepares skills, domains, project counts, and certification counts for the existing AI schema.
- Resume parsing now receives a server-generated manual profile based on the authenticated student's saved profile and a profile-scoped trusted ERP record, where one exists: [uploadResume](backend/src/controllers/profile.controller.js#L209).
- Existing AI feature transformation is in [model/preprocessing/preprocessor.py](model/preprocessing/preprocessor.py#L65); the existing resume/manual merge is in [ai-service/app/resume/mapper.py](ai-service/app/resume/mapper.py#L15). Those AI/model implementations are team-owned and are not counted as Lakshya's individual implementation.

### Sprint 3 — Model API service development

**Status: Completed (100%, 5/5).**

- Express calls the existing FastAPI `/api/v1/recommend?explain=true` contract through [requestRecommendations](backend/src/services/recommendation.service.js#L259).
- Recommendation candidates, SHAP details, and roadmaps are mapped for frontend/API persistence in [mapCandidate](backend/src/services/recommendation.service.js#L190).
- The adapter maps timeouts, unavailable services, rejected inputs, invalid JSON, and unusable results to explicit API errors.
- Backend tests exercised the recommendation request, successful response, unavailable service, timeout, invalid response, and explanation mapping.
- The Random Forest model and AI service internals are not attributed to Lakshya. The gateway reuses them without retraining or replacing the model.

### Sprint 4 — Resume processing API integration (active sprint)

**Status: Resume parsing is live-tested; model-backed recommendation/SHAP remains blocked.**

| Assigned work | Before | After | Evidence / result |
|---|---|---|---|
| Integrate resume processor and Express upload gateway | Partial | Complete | Existing authenticated `POST /api/profile/resume` route in [profile.routes.js](backend/src/routes/profile.routes.js#L27); controller loads caller profile and linked ERP data. |
| Support PDF/DOCX; validate type, size, and empty files | Implemented, untested | Complete | Multer memory upload and 5 MiB limit in [profile.routes.js](backend/src/routes/profile.routes.js#L10); gateway validation in [parseResume](backend/src/services/resume.service.js#L10); tests cover unsupported, empty, and oversized inputs. |
| Forward multipart correctly and process manual/student inputs | Partial | Complete | `file` and generated JSON `manual_profile` are forwarded to FastAPI; the profile is built from trusted records, not client multipart fields. See [resume.service.js](backend/src/services/resume.service.js#L32) and [profile.controller.js](backend/src/controllers/profile.controller.js#L214). |
| Validate and return mapped features | Partial | Complete | Gateway rejects a map unless it has exactly 48 finite values in `[0,1]`, validates `merged_profile`, and returns `mappedFeatures` in the upload response without persisting it. |
| Preserve manual data and integrate resume-based recommendations | Partial | Complete | Recommendation adapter deduplicates skill/domain values case-insensitively, gives manual values first priority, adds resume-only values, and uses positive manual counts before extracted counts: [recommendation.service.js](backend/src/services/recommendation.service.js#L20). |
| Return recommendations and SHAP explanations | Implemented, untested | Complete | Existing recommendation mapping persists model results and explanation metadata; test covers resume-backed input and SHAP mapping. |
| Handle parser failures and protect resume privacy | Partial | Implemented and tested | Timeout/unavailability and malformed upstream responses are mapped to errors; upload tests assert no raw buffer is persisted. File bytes and 48-feature map are not stored in MongoDB. |
| Document the contract and test the integration flow | Partial | Implemented; mock- and live-tested | Updated [docs/API_CONTRACT.md](docs/API_CONTRACT.md), [backend/README.md](backend/README.md), and `backend/test/api.test.js`; actual parser call was verified through Express, but model-backed recommendations remain blocked. |

The AI service's local parser returns `mapped_features` and `merged_profile` from `POST /api/v1/resume/parse` ([ai-service/app/main.py](ai-service/app/main.py#L257), [ai-service/app/resume/schemas.py](ai-service/app/resume/schemas.py#L25)). The current gateway validates the contract and exposes the feature map only in the upload response; parsed skills/domains/counts are the persisted data used later by recommendation generation.

### Sprint 5 — Node.js/Express–FastAPI integration (future sprint)

**Status: Partially implemented (75.0%, 6/8).**

- Express-to-FastAPI adapter, `AI_SERVICE_URL`/timeouts, production environment checks, and readiness probes are implemented. The live resume workflow exercised Express, FastAPI, and isolated MongoDB; database outage and FastAPI unavailability both caused readiness/health to return 503.
- MongoDB profile/resume persistence, backup, restore, and non-overwrite behavior were tested on an isolated database. Frontend API calls remain in [frontend/src/api/client.ts](frontend/src/api/client.ts).
- Frontend calls the Express API through [frontend/src/api/client.ts](frontend/src/api/client.ts); the Vite production bundle builds. Full TypeScript project build fails because Node types are excluded by the app tsconfig; `@types/node` is already declared.
- No approved ERP API/credentials are configured. `POST /api/profile/erp` deliberately returns `503 SERVICE_UNAVAILABLE`; no ERP data was fabricated.
- Common response/error middleware, service URL configuration, rate limiting, and privacy-preserving request logging are implemented. Recommendation model inference is still blocked by missing approved artifacts.

### Sprint 6 — Backend testing and deployment (future sprint)

**Status: Partially implemented (85.7%, 6/7).**

- Current backend tests passed (16/16); artifact-independent Python tests passed (90/90), with 36 model integration tests separately identified and blocked pending approved artifacts.
- Hosted GitHub Actions backend quality workflow passed, including Node/Python audits, Compose validation, backend image build, and the sensitive-file check.
- Live checks covered auth/profile isolation, resume content/type/size validation, FastAPI/Mongo outages, recovery, and six concurrent synthetic resume uploads. Recommendation inference/SHAP remains unverified because the approved model and ERP data are unavailable.
- Backup/restore succeeded in an isolated Mongo database. Compose configuration and the backend image build passed; the AI image build was blocked by a PyPI network timeout, so no complete deployment is claimed.
- Backend setup, API, operations, backup/recovery, model-artifact, and security notes are documented. Production hosting and external credentials remain future work.

## API endpoint audit

### Express gateway

All student routes below require a valid external bearer token; health is public. Tests described here use local in-process HTTP and mocked Mongo/FastAPI dependencies unless explicitly stated.

| Method and route | Purpose | Status / test status | Frontend integration | Notes |
|---|---|---|---|---|
| `GET /api/health/live` | Express process liveness | Live-tested: `200` | Used by backend operations, not a student screen | Public; does not check dependencies. |
| `GET /api/health` | MongoDB connectivity | Live-tested: `200` normally, `503` during controlled Mongo outage | Used by backend operations, not a student screen | Public; Mongo-only readiness check. |
| `GET /api/health/ready` | MongoDB plus AI model readiness | Live-tested: `503` with missing model and with FastAPI stopped | Used by deployment probes | Public; returns 200 only when both dependencies are ready. |
| `GET /api/profile` | Return caller profile, linked ERP and resume metadata | Live-tested: authenticated retrieval returned saved profile/resume data | Integrated through `studentApi` | Reads only records scoped to the caller. |
| `PUT /api/profile` | Create/update editable profile | Implemented; validation/provenance tests pass | Integrated | Browser cannot set trusted ERP/resume provenance. |
| `POST /api/profile/erp` | Request ERP refresh | Implemented as blocked response | Integrated as API surface | Always returns `503` until an approved connector exists. |
| `POST /api/profile/resume` | Upload, parse, and store resume metadata | Live-tested: actual PDF request traversed Express → FastAPI → MongoDB, returned 201 | Integrated via `studentApi.uploadResume` | PDF/DOCX, max 5 MiB, in-memory bytes; map only returned during upload. |
| `GET /api/recommendations` | List caller's recommendations | Implemented; not directly tested this session | Integrated | Pagination and category filtering. |
| `POST /api/recommendations` | Generate and persist recommendations | Mocked route tests pass; live request correctly returned 422 without a trusted ERP snapshot | Integrated | Actual model inference/SHAP not attempted; artifact absent. |
| `GET /api/recommendations/:id` | Get owned recommendation | Implemented; not directly tested this session | Integrated | Ownership enforced. |
| `GET /api/recommendations/:id/explanation` | Get stored explanation | Implemented; not directly tested this session | Integrated | SHAP data is stored in recommendation output. |
| `GET /api/recommendations/:id/roadmap` | Get stored roadmap | Implemented; not directly tested this session | Integrated | Roadmap depends on model catalog output. |
| `GET /api/history` | Paginated run history | Implemented; controller test passes | Integrated | One highest-ranked summary per run. |

The route declarations are in [backend/src/routes/profile.routes.js](backend/src/routes/profile.routes.js#L27), [recommendation.routes.js](backend/src/routes/recommendation.routes.js#L8), [history.routes.js](backend/src/routes/history.routes.js#L8), and [health.routes.js](backend/src/routes/health.routes.js#L6).

### Internal FastAPI service on this branch

| Method and route | Purpose | Branch-local status | Gateway use / test status |
|---|---|---|---|
| `GET /health` | AI service liveness | Live-tested: returned `{"status":"ok","service":"ai-service"}` | Not used by gateway. |
| `GET /api/v1/model-info` | Model metadata/status | Implemented; live `503 MODEL_NOT_READY` without artifact set | Not used by gateway. |
| `GET /api/v1/tech-stacks` | Stack catalog | Implemented | Not used by gateway. |
| `POST /api/v1/recommend` | Top-K recommendations; `?explain=true` adds SHAP | Implemented; currently blocked | Gateway calls the explain variant; missing artifacts return `503 MODEL_NOT_READY`. No live inference. |
| `POST /api/v1/recommend/explain` | Recommendation alias with explanations | Implemented; model-readiness gated | Not called by gateway. |
| `POST /api/v1/explain` | Dedicated explanation | Implemented; model-readiness gated | Not called by gateway; readiness test verifies 503 without artifacts. |
| `GET /api/v1/explain/global-importance` | Global feature importance | Implemented; model-readiness gated | Not called by gateway; readiness test verifies 503 without artifacts. |
| `POST /api/v1/resume/parse` | PDF/DOCX extraction, manual merge, 48-feature mapping | Live-tested through the Express gateway | Actual resume parser returned 48 finite normalized features; manual Python beginner value won over resume-extracted Python; test PDF and extracted resume data were synthetic. |

The requested `/api/v1/resume/extract` and `/api/v1/recommend/from-resume` paths are **not present on `lakshya`**. `origin/main` has a teammate commit `d6783d1` with additional resume routes/pipeline, but it was not copied, merged, or attributed to Lakshya. The current implementation composes the branch-local `/resume/parse` and `/recommend` contracts.

### Missing APIs / integration contracts

- **Trusted ERP refresh:** route exists but is intentionally unavailable (`503`); implementation needs the institution-approved connector contract and credentials.
- **Identity provider:** no registration/login/refresh-token routes; tokens are expected from an external issuer. This is a deployment integration, not implemented local auth.
- **Project requirements:** current profile/model API does not accept a structured project-requirements payload. Add one only if the product requirement confirms that project requirements must affect ranking; the current model input is student-centric.
- No vector database or embedding endpoint is used by this Random Forest recommendation architecture.

## Individual backend contribution evidence

The following are Lakshya-authored commits shown in Git history. Contributions below exclude the teammate-owned model training, dataset, AI resume pipeline, and unrelated frontend UI work.

| Commit | Verified contribution |
|---|---|
| `222bec6b4b60a0fb8600b781fa024f45f09b7ddc` | Initial backend architecture and API setup; added `docs/backend-architecture.md` and backend app foundation. |
| `a5b43d48ebccb62650f2fc02ed6ae44d0480d60d` | Backend API foundation: database/environment setup, health route, profile/ERP schemas, error handling, setup/API docs. |
| `96a73b1db081c0616aee0795fe052428afb77553` | Authenticated profile/recommendation routes, controllers, resume gateway/persistence, Mongoose recommendation model, and API tests. |
| `db7bff198f01a6db44982bcad9e9b2b2bc43dcba` | Frontend-to-API system integration. Frontend UI work is not counted as backend implementation. |
| `e760292dd986185727f3966a45bff20cf4c7dd4b` | Resume upload persistence hardening and tests. |
| `8a9838d` | Manual-profile multipart forwarding, strict feature-map/merged-profile validation, manual-first recommendation merge, resume integration tests, and frontend response typing. |
| `b6d072f` | Express security hardening, configurable rate limits and health checks, and fail-closed AI model readiness with tests. |
| `deca5e9` | Backend/AI Dockerfiles, internal-network Compose configuration, least-privilege Mongo setup, and safe backup/restore tooling. |

Commit `6c896c7` is a frontend taxonomy change and is excluded from backend completion. AI model/dataset/resume parser implementation in teammate commits is not counted as Lakshya's individual work. Git author is configured as Lakshya Jain; this work remains on `lakshya`.

### Repository evidence and attribution caveats

- `REPO_CONTEXT.md` describes a different teammate role; the Form-2 responsibilities supplied for Lakshya and Lakshya-authored Git changes were used for this individual audit.
- Root `README.md` and `PROGRESS.md` contain team-level sprint/model claims. Their historical “95 passing tests” statement was not independently confirmed as a full-suite result in this session; the executed results are the 13 backend tests and 27 selected AI/resume tests listed below.
- `backend/scripts/seed.js` provisions synthetic development data. It is not a trusted ERP connector or evidence of live institutional data.
- Existing `weekly_reports/` content is team Form-3 PDF reporting through October 2026. This session added a Lakshya-specific weekly report without replacing or deleting those files.
- The fetched `origin/main` includes teammate AI/resume work, notably commit `d6783d1`; it is not part of local `lakshya` and was neither merged nor attributed to Lakshya.

## Earlier verification results (3 December; superseded by the continuation addendum)

| Command | Result | Scope and caveats |
|---|---|---|
| `npm test --prefix backend` | **13 passed, 0 failed, 0 skipped** | Node suite; FastAPI/Mongo service boundaries are mocked. Includes auth, profile scoping, rate-limit, unavailable/timeout/invalid response checks. |
| `PYTHONPATH=ai-service /tmp/f096-audit-venv/bin/python -m pytest -q tests/test_model_readiness.py tests/test_resume_extraction_and_mapping.py tests/test_preprocessing.py tests/test_dataset_schema.py tests/test_resume_parser.py` | **27 passed, 0 failed, 0 skipped** | Selected AI/readiness/resume/schema tests. One Starlette/httpx deprecation warning. The full model-inference suite was not run without the approved artifact. |
| `PYTHONPATH=ai-service /tmp/f096-audit-venv/bin/python -m pytest -q tests/test_api_integration_qa.py tests/test_explainability_qa.py tests/test_model_inference_qa.py tests/test_preprocessing_qa.py tests/test_roadmap_qa.py` | **23 passed, 0 failed, 0 skipped** | Existing QA contract checks use mock predictors and synthetic fixtures; not live inference. |
| Live Express/FastAPI/Mongo checks | **Passed where available** | Express `/api/health/live` and `/api/health` returned 200; readiness returned 503 for absent model artifacts. FastAPI `/health` returned 200, `/ready`, model-info, and recommendation returned 503. Default lifespan logged missing artifacts and did not invoke training. |
| Live authentication and upload validation | **Passed** | Synthetic profile create/read 200; another subject read 404; expired token 401; unsupported, oversized, and corrupt upload responses 415, 413, and 422. Six concurrent synthetic PDF uploads returned 201; associated records were removed afterward. |
| Controlled upload load sample | **6/6 successful** | Six concurrent synthetic PDF uploads: 200.9 ms batch wall time, 29.87 requests/s, median 187.4 ms, p95 193.5 ms. One small local run; not a capacity/SLA claim. |
| Dependency outage checks | **Passed** | Stopping FastAPI made Express readiness return 503; stopping isolated Mongo made Express database health return 503. Mongo restarted healthy and Express health returned 200. |
| MongoDB backup/restore drill | **Passed** | One synthetic document was dumped, restored into a new `f096_restore_*` database and count-verified; a second restore to the existing target was refused. No production data was involved. |
| Compose and static validation | **Passed** | `docker compose config --quiet`, shell syntax checks, Node/Python syntax checks, and `git diff --check`. Backend image build passed; AI image build was blocked by PyPI timeout. |
| `npm audit --prefix backend --omit=dev` | **0 vulnerabilities** | Production dependencies after Mongoose upgrade; this does not represent a full repository audit. |
| Live recommendation / SHAP / ERP | **Not verified / blocked** | No approved model artifact or ERP connector/record. Recommendation remains safely blocked; no retraining or fabricated ERP data. |
| `npm run build --prefix frontend` | **Failed before Vite build** | Existing teammate-owned `frontend/tsconfig.app.json` excludes Node types; no frontend config was changed. |
| `cd frontend && ./node_modules/.bin/vite build` | **Passed** | Vite application bundle built successfully. |
| Focused TypeScript check of `frontend/src/api/client.ts` | **Passed** | Isolated check of the changed API client type. |

Automated tests: **63 passed, 0 failed, 0 skipped** across the 13 backend tests, 27 selected AI/readiness/resume tests, and 23 mock-based QA contract tests. Manual live probes are reported separately. Recommendation/SHAP inference was not attempted because the approved artifact is missing; the new FastAPI readiness guard prevented startup/inference from auto-training. No live ERP or external identity provider was contacted.

## Technical blockers and production readiness

1. **Model artifact not provisioned:** repository searches across local refs and fetched `origin/{lakshya,main,nishant}` found no serialized artifact; `git lfs ls-files` is empty and no `.gitattributes` is present. `model/saved_models/` contains only `.gitkeep`, `evaluation_metrics.json`, and `model_metadata.json`. The metadata records `RandomForestClassifier`, version `1.0.0-rf`, 48 features, 7 classes, and a 2026-10-22 training timestamp; these metrics/metadata do not contain a runnable model.
2. **ERP connector absent:** recommendations require an already-linked trusted ERP record. `POST /api/profile/erp` returns `503`; no data or connector was fabricated.
3. **Live recommendation/SHAP not verified:** Express recommendation returned 422 for a profile without a trusted ERP snapshot. Direct FastAPI model-info/recommendation checks returned 503 `MODEL_NOT_READY`; the readiness guard prevented model loading/training and no inference or SHAP calculation occurred.
4. **Frontend typecheck issue:** `@types/node` is already declared in the frontend dev dependencies, but [frontend/tsconfig.app.json](frontend/tsconfig.app.json) sets `types` to only `["vite/client"]`, excluding Node modules referenced by `taxonomy.test.ts`. The smallest fix is adding `"node"` to that `types` list; this is a teammate-owned frontend config, so it was not modified without approval.
5. **Production deployment not verified:** Compose and container files exist and validate, but the AI image build hit PyPI network timeouts and the full stack was not deployed. TLS, managed secrets, production hosting, observability, off-host/scheduled backup, and larger load targets remain.
6. **AI-service CORS:** FastAPI now denies browser origins by default. Configure exact `AI_CORS_ORIGINS` values only if direct browser access is approved; the Compose topology keeps FastAPI private.

**Readiness:** the local resume path, failure behavior, and recovery tooling are verified on isolated services. Full recommendation/SHAP and production readiness are **not established** until the approved model artifact, ERP/identity integration, and production deployment/recovery dependencies are resolved.

### Security and operations review

- **Authentication:** Express enforces HS256, minimum 32-byte secret, 15-minute token age, and bounded non-empty `sub`; optional issuer/audience checks are configurable. A live synthetic expired token returned 401; no real token issuer was contacted.
- **Authorization:** profile queries are scoped to authenticated subjects. A synthetic second subject received 404 for another user's profile; test records were removed.
- **CORS:** Express uses exact configured origins; FastAPI is disabled for browser origins by default and accepts only configured exact `AI_CORS_ORIGINS`, without credentials. Compose keeps the AI service private.
- **Uploads:** one in-memory file, 5 MiB limit, PDF/DOCX allowlist and parser validation. Live unsupported/oversized/corrupt requests were rejected; successful raw bytes are not persisted.
- **Timeouts and errors:** configured FastAPI timeouts and Mongo server-selection bounds; mocks cover timeout, unavailable service, and malformed responses. Live FastAPI and Mongo outages returned 503 and Mongo recovered after restart.
- **Logging:** Express omits request URLs, query strings, IPs, headers, and bodies from request logs; server errors log request ID/status/error type only. Review retention and third-party parser logs before production.
- **Readiness:** `/api/health/live` is process liveness, `/api/health` checks Mongo, and `/api/health/ready` checks Mongo plus FastAPI `/ready`. Live responses were 200/200/503 with missing model artifacts.
- **Package security:** `npm audit --prefix backend --omit=dev` reports zero production dependency vulnerabilities after the Mongoose update; dev and whole-repository dependencies were not certified.

### Model artifact request for the AI model developer

The model loader expects artifacts under `model/saved_models/`:

1. `rf_tech_stack_model.joblib` — required joblib bundle. `model/training/train.py` writes a dictionary with `model`, `classes`, and `feature_names`; expected model version from current metadata is `1.0.0-rf`.
2. `preprocessor.joblib` — the matching serialized `StudentDataPreprocessor` generated alongside the model. The current predictor can instantiate a fallback preprocessor if absent, but it should be supplied and version-matched for an approved model deployment.
3. `model_metadata.json` — metadata for the exact same training run (version, timestamp, feature count/classes, hyperparameters, evaluation metrics). A metadata file exists in the repository, but it does not prove that the absent model bundle corresponds to it.

Ask the AI model developer for the approved three-file artifact set for the selected commit/model version, a checksum for each file, the source commit/training run, Python/scikit-learn/NumPy/joblib compatibility versions, and confirmation that the artifact is trained, evaluated, and approved for inference. Do not copy model files from another branch or retrain in the backend branch without model-owner approval.

### ERP integration readiness

The only backend-side representation is `ERPRecord` ([backend/src/models/ERPRecord.js](backend/src/models/ERPRecord.js)); the HTTP handler `requestErpRefresh` in [backend/src/controllers/profile.controller.js](backend/src/controllers/profile.controller.js#L204) currently returns 503. It is not an implemented connector interface. Before implementation, obtain from the college ERP owner:

- Approved sandbox and production base URLs, endpoint paths, and API version.
- Authentication method, service-account credentials/secret delivery, required scopes/roles, IP allowlists, and rotation process.
- Student lookup key and its authorization/consent model; the backend needs a trusted mapping from authenticated user/profile to ERP student ID.
- Response schema and semantics for branch, semester, academic year, CGPA and scale, course codes/names, marks/grades/credits, attendance, and missing/updated records.
- Pagination, rate limits, timeouts, retry policy, idempotency, sync cadence/webhooks, error codes, and audit requirements.

No live ERP calls or records were used. The live MongoDB tests used only synthetic, short-lived test identities and a disposable database.

## Prioritized remaining roadmap

| Priority / task | Why required | Files / components | Dependencies | Estimate | Expected outcome and acceptance criteria |
|---|---|---|---|---:|---|
| **P0 — Provision approved Random Forest artifact** | Model endpoints now fail closed with 503; live inference/SHAP remains unavailable. | `model/saved_models/`; model deployment configuration | AI/model owner supplies approved compatible model, preprocessor, metadata | 0.5–1 day after delivery | Startup loads the approved artifacts without training; `/ready` and `/api/v1/model-info` are ready; controlled recommendation and SHAP smoke tests pass. |
| **P0 — Obtain trusted ERP integration contract** | Recommendation generation requires authoritative academic data; current refresh endpoint returns `503`. | `backend/src/controllers/profile.controller.js`, `backend/src/routes/profile.routes.js`, `backend/src/models/ERPRecord.js`; add ERP adapter only after contract approval | Institution API/schema, credentials, field mappings, consent/security approval | 2–4 days after access | Authenticated sync stores only validated records scoped to a profile; source and sync status are auditable; errors never create synthetic ERP data; recommendation flow uses the newly linked record. |
| **P1 — Automate MongoDB failure/recovery probes** | Live isolated outage/recovery and backup restore passed, but these checks are not repeatable in CI. | `backend/src/config/database.js`, `backend/src/models/`, `backend/test/` | Disposable test MongoDB and agreed test lifecycle | 0.5–1 day | Repeatable tests cover connection loss, persistence constraints, ownership, readiness, and safe DB error responses. |
| **P1 — Make live resume integration repeatable** | A real local Express-to-FastAPI resume flow and six-upload sample passed, but they are manual and not committed as opt-in integration tests. | Add an opt-in test under `backend/test/` only if maintainers approve test-service conventions | Test MongoDB and FastAPI resume dependencies; no model artifact required | 0.5 day | Test verifies multipart forwarding, 48 finite normalized values, manual precedence, validation failures, and no raw bytes/feature map persisted. |
| **P1 — Repair frontend full typecheck** | `npm run build` fails because Node types are excluded by TypeScript configuration (not absent from dependencies). | `frontend/tsconfig.app.json` | Frontend maintainer approval; teammate-owned file | 0.1 day | Add `"node"` to `compilerOptions.types`, then `npm run build` completes TypeScript and Vite stages. |
| **P2 — Complete production deployment and operations** | Compose and backup/restore are configured and locally validated, but the AI image build was blocked and no production environment or scale target is approved. | `compose.yaml`, Dockerfiles, `docs/backend-operations.md`, `scripts/` | Hosting target, package-registry access, secret manager, TLS/reverse proxy, model artifact, operational targets | 2–4 days after dependencies | Full stack builds and runs; probes pass with approved model; scheduled encrypted backups restore to a new database; metrics and a measured workload baseline meet agreed thresholds. |
| **P3 — Confirm project-requirements feature scope** | Current recommendation input does not represent a student's project requirements. | API contract, recommendation request schema/adapter, model input only if approved | Product/mentor decision and compatible model feature contract | 1–3 days after decision | Either document student-only ranking as final scope or add a versioned, validated requirement input supported by the model; tests prove no unsupported field is silently ignored. |

## Technologies and working functionality

- **Node.js/Express:** browser-facing REST API, validation, authentication middleware, error responses, and FastAPI gateway.
- **MongoDB/Mongoose:** profile, linked ERP snapshot, resume metadata, and recommendation persistence; isolated CRUD, outage/recovery, backup, restore, and overwrite refusal were verified. Production backup scheduling/offsite storage remain.
- **FastAPI / scikit-learn Random Forest:** existing model service reused for ranking. Model ownership/training is outside Lakshya's backend contribution.
- **SHAP:** model explanation fields are passed through and mapped for frontend responses; no SHAP code was added in this session.
- **React/Vite frontend:** consumes the Express API; production bundle succeeds.
- **Current verified workflow:** authenticated profile creation/retrieval → in-memory PDF upload → Express multipart proxy → FastAPI parser/manual merge → validated 48-feature result → Mongo resume metadata persistence/linking. Recommendation adapter/SHAP mapping have mock coverage; live model inference remains blocked.

## Mentor presentation summary

**Role:** Backend Development and System Integration.

**Completed:** Express APIs, JWT validation, profile isolation, MongoDB persistence, FastAPI gateway, and resume upload. This session added API/upload rate limits, production configuration guards, privacy-preserving logs, liveness/readiness checks, fail-closed model readiness, container configuration, and Mongo backup/restore scripts. Live synthetic checks verified expiry/isolation, invalid upload rejection, service outage responses, backup recovery, and six concurrent resume uploads.

**Challenge and resolution:** Resume parsing could extract skills but the gateway did not send saved student data or validate/use the mapped feature response. The gateway now builds the parser input only from the authenticated profile and a profile-scoped ERP record, returns the validated feature map transiently, and keeps raw bytes/maps out of MongoDB. Manual skill/domain/count values take precedence during recommendations.

**Remaining:** approved model artifacts, ERP contract/access, real identity-provider claims, full AI image build and production hosting, off-host backup scheduling, larger load testing, and frontend TypeScript config approval. Sprint 1–4 remains 99.0%; the six-sprint task score is 92.1%, not a production-readiness score.

### Two-minute Hinglish explanation

“Mera role F-096 project mein Backend Development aur System Integration ka hai. Node.js aur Express backend frontend ke liye gateway hai: yeh externally issued JWT validate karta hai, student records ko token subject ke saath scope karta hai, MongoDB mein profile aur recommendation metadata rakhta hai, aur resume/model requests FastAPI ko forward karta hai.

Is session mein maine backend security aur operations harden kiye: API aur resume rate limits, production environment validation, privacy-preserving request logs, liveness/readiness checks, aur missing model artifacts par fail-closed behavior. Resume files memory mein process hoti hain; raw bytes aur 48-feature map persist nahi hote. Gateway PDF/DOCX type aur 5 MiB limit enforce karta hai, parsed feature map validate karta hai, aur manual student information ko resume extraction se priority deta hai.

13 backend tests, 27 AI readiness/resume tests, aur 23 mock-based QA tests pass hue. Isolated MongoDB backup/restore test successful tha. Live checks mein expired token 401, doosre user ka profile 404, invalid uploads rejected, Mongo/FastAPI outage par 503, aur chhe concurrent synthetic uploads successful rahe. Yeh chhota local load sample production capacity ka claim nahi hai.

Approved Random Forest artifacts aur trusted ERP connector abhi available nahi hain. Isliye recommendation inference aur SHAP ko live test nahi kiya; readiness safely 503 deti hai aur startup retraining nahi karta. Production deployment, scheduled off-site backup, real identity-provider configuration, aur frontend TypeScript config approval bhi pending hain. Active Sprint 4 tak task completion 99% hai; sabhi six sprints ka task score 92.1% hai, production readiness nahi.”

## Local execution commands

Set `MONGODB_URI`, a valid external-issuer `JWT_SECRET` (minimum 32 UTF-8 bytes), and `AI_SERVICE_URL` in the local, untracked `backend/.env`; never commit that file.

```bash
# Terminal 1 — start FastAPI (from repository root)
# With model artifacts absent, parsing remains available while readiness/inference return 503.
python -m pip install -r requirements.txt
python -m uvicorn --app-dir ai-service app.main:app --host 127.0.0.1 --port 8000

# Terminal 2 — Express (from backend/)
npm ci
npm run dev

# Backend tests (from repository root)
npm test --prefix backend

# Safe selected AI/resume tests (from repository root)
PYTHONPATH=ai-service python -m pytest -q \
  tests/test_model_readiness.py \
  tests/test_resume_extraction_and_mapping.py \
  tests/test_preprocessing.py \
  tests/test_dataset_schema.py \
  tests/test_resume_parser.py

# Existing mock-based contract QA tests
PYTHONPATH=ai-service python -m pytest -q \
  tests/test_api_integration_qa.py \
  tests/test_explainability_qa.py \
  tests/test_model_inference_qa.py \
  tests/test_preprocessing_qa.py \
  tests/test_roadmap_qa.py
```

The resume parser tests use `reportlab`; install it only in a development/test environment if it is missing. FastAPI startup checks for approved model artifacts and does not invoke training when they are absent. Inference and SHAP return `503 MODEL_NOT_READY` until the model owner provides the approved matching artifacts.

## Git and scope notes

- The previous report's history cleanup and safety-branch notes describe the earlier December 3 session; they are historical.
- This continuation began from published `origin/lakshya` commit `df33730864abcd5c298eecafc0f783b3d50c9a27`. Changes recorded below were not merged from teammate branches.
- The resume gateway implementation is recorded in commit `8a9838d` (`feat(backend): complete resume processing gateway`).

## 16 December continuation — failure classification and final verification

This addendum supersedes earlier automated-test counts above. Initial diagnostics identified the following 14 failures:

| Test name and file | Expected behavior | Actual behavior | Root cause / external dependency | Genuine code defect? | Required correction |
|---|---|---|---|---|---|
| `test_model_info_endpoint` — `tests/test_api.py` | HTTP 200 with loaded model metadata | HTTP 503 `MODEL_NOT_READY` | Module-global `TestClient(app)` was not entered as a context manager, so FastAPI lifespan never initialized readiness. Approved model artifacts are also required for the expected 200. | Test-harness lifecycle defect; API's fail-closed 503 was correct without readiness. | Use `model_client`, which enters lifespan, and mark as `model_integration`; execute only after model-owner approval/checksums. |
| `test_recommendation_endpoint_valid_payload` — `tests/test_api.py` | HTTP 200 with IoT recommendations | HTTP 503 `MODEL_NOT_READY` | Same client/lifespan issue; inference also requires the approved model and preprocessor. | Test-harness lifecycle defect; no API defect established. | Context-managed fixture and model-integration marker; approved artifacts remain external. |
| `test_recommendation_minimal_payload` — `tests/test_api.py` | HTTP 200 using profile defaults | HTTP 503 `MODEL_NOT_READY` | Same client/lifespan issue; model/preprocessor absent or unapproved. | Test-harness lifecycle defect; no API defect established. | Context-managed fixture and model-integration marker; approved artifacts remain external. |
| `test_recommendation_with_explain_query_param` — `tests/test_api.py` | HTTP 200 with SHAP explanation | HTTP 503 `MODEL_NOT_READY` | Same client/lifespan issue; model, preprocessor, metadata and SHAP dependencies required. | Test-harness lifecycle defect; no API defect established. | Context-managed fixture and model-integration marker; approved artifacts remain external. |
| `test_recommendation_explain_dedicated_endpoint` — `tests/test_api.py` | HTTP 200 with explanation | HTTP 503 `MODEL_NOT_READY` | Same client/lifespan issue; approved model/SHAP artifacts unavailable. | Test-harness lifecycle defect; no API defect established. | Context-managed fixture and model-integration marker; approved artifacts remain external. |
| `test_api_explain_endpoint_with_explicit_stack` — `tests/test_api_sprint4.py` | HTTP 200 with explicit-stack explanation | HTTP 503 `MODEL_NOT_READY` | Same module-global client failed to enter lifespan; approved model/SHAP files unavailable. | Test-harness lifecycle defect; no API defect established. | Context-managed fixture and model-integration marker; approved artifacts remain external. |
| `test_api_explain_endpoint_default_top_stack` — `tests/test_api_sprint4.py` | HTTP 200 with default-stack explanation | HTTP 503 `MODEL_NOT_READY` | Same client/lifespan issue; approved model/SHAP files unavailable. | Test-harness lifecycle defect; no API defect established. | Context-managed fixture and model-integration marker; approved artifacts remain external. |
| `test_api_recommend_backward_compatibility` — `tests/test_api_sprint4.py` | HTTP 200 with backward-compatible recommendation payload | HTTP 503 `MODEL_NOT_READY` | Same client/lifespan issue; approved model/preprocessor unavailable. | Test-harness lifecycle defect; no API defect established. | Context-managed fixture and model-integration marker; approved artifacts remain external. |
| `test_api_recommend_with_explain_flag_and_resume_features` — `tests/test_api_sprint4.py` | HTTP 200 with recommendation and explanation | HTTP 503 `MODEL_NOT_READY` | Same client/lifespan issue; approved model/preprocessor/SHAP files unavailable. | Test-harness lifecycle defect; no API defect established. | Context-managed fixture and model-integration marker; approved artifacts remain external. |
| `test_api_global_feature_importance_endpoint` — `tests/test_api_sprint4.py` | HTTP 200 with global SHAP values | HTTP 503 `MODEL_NOT_READY` | Same client/lifespan issue; approved model and SHAP dependencies unavailable. | Test-harness lifecycle defect; no API defect established. | Context-managed fixture and model-integration marker; approved artifacts remain external. |
| `test_api_explain_endpoint` — `tests/test_explainability.py` | HTTP 200 with explanation contract | HTTP 503 `MODEL_NOT_READY` | Same module-global client did not enter lifespan; approved model/SHAP files unavailable. | Test-harness lifecycle defect; no API defect established. | Context-managed fixture and model-integration marker; approved artifacts remain external. |
| `test_evaluate_saved_model_holdout` — `tests/test_evaluation.py` | Holdout metrics from saved model | `FileNotFoundError` for saved model | No owner-approved model bundle is tracked/provisioned. | No implementation defect established; external model dependency. | Supply approved model, preprocessor and matching metadata with provenance/checksums; keep test enabled. |
| `test_evaluate_saved_model_full_dataset` — `tests/test_evaluation.py` | Full-dataset evaluation from saved model | `FileNotFoundError` for saved model | Same absent approved model bundle. | No implementation defect established; external model dependency. | Supply approved model, preprocessor and matching metadata with provenance/checksums; keep test enabled. |
| `test_evaluate_saved_model_json_export` — `tests/test_evaluation.py` | Evaluation result exported as JSON | `FileNotFoundError` for saved model | Same absent approved model bundle. | No implementation defect established; external model dependency. | Supply approved model, preprocessor and matching metadata with provenance/checksums; keep test enabled. |

**Artifact provenance:** local ignored joblib/metadata files appeared during earlier diagnosis and were found to have no approved owner provenance. An earlier diagnostic run inadvertently deserialized them before that was recognized. Their test results are not treated as valid model verification. They are not tracked or used in the verification below. Current model-loading code requires three owner-supplied SHA-256 values before deserialization; predictor construction no longer trains a model.

**Changes made in this continuation:** added explicit artifact checksums and fail-closed readiness; constrained resume input reads to 5 MiB plus a sentinel byte; bounded DOCX archive entries/expanded sizes/ratios and validated required structure without extraction; validated finite academic inputs and extracted values; normalized duplicate skills/interests; restricted FastAPI CORS to exact optional origins; propagated gateway request IDs and cancellation/timeout signals; added a CI workflow and regression tests; updated pypdf to 6.21.4. No ERP connector or approved model was fabricated or imported.

### Current verified results

| Area | Result |
|---|---|
| Backend Node tests | **16 passed, 0 failed, 0 skipped** |
| Python artifact-independent tests | **90 passed, 0 failed, 36 deselected** |
| Model-dependent suite | **36 collected; not run** because approved compatible artifacts/checksums are unavailable |
| Synthetic/mock QA selection | **23 passed**; included in the artifact-independent suite and not additive |
| Mock-only AI/API QA selection | **23 passed, 0 failed**; overlaps the artifact-independent suite |
| Live model / ERP tests | **Not run / externally blocked**; no approved artifacts or trusted ERP connector |
| Dependency audits | Node `npm audit --omit=dev`: **0 vulnerabilities**; `pip-audit`: **no known vulnerabilities** |
| Compose and syntax checks | **Passed** with CI-style placeholder environment values |
| Backend container | **Build passed** with `backend/` as build context |
| AI container | **Blocked** by Docker outbound TLS timeout to `files.pythonhosted.org`; host package access and Docker DNS worked. No unsafe network workaround was used. |
| Hosted CI | **Passed** on `1e9d26cf6bb55030c4b3a4909528a555b6163622` (run [49779037455](https://github.com/krish2904-lak/SKIT-IOT-2023-2027-096/actions/runs/49779037455)); all 13 job steps succeeded, and no Node.js 20 deprecation annotation appeared. |
| Git hygiene | Final staged diff, secret/sensitive-file checks, and whitespace check passed; all changes are committed and pushed to `origin/lakshya`. |

The 41-task score remains **37.75/41 = 92.1% overall**, and active Sprint 4 remains **25.75/26 = 99.0%**. No score increase is applied: model/ERP and production deployment remain blocked, while the verified CI workflow does not change the existing task-point allocation.

### Performance qualification

Controlled loopback benchmark used synthetic profiles and mocked resume parsing only; each scenario had zero failures:

| Endpoint | Concurrency | Requests | Avg ms | P95 ms | Requests/sec |
|---|---:|---:|---:|---:|---:|
| Authenticated profile GET | 5 | 100 | 9.43 | 30.85 | 478.41 |
| Authenticated profile GET | 10 | 100 | 11.66 | 22.74 | 835.28 |
| Authenticated profile GET | 25 | 100 | 24.01 | 81.82 | 950.18 |
| Authenticated profile GET | 50 | 100 | 38.09 | 62.74 | 1053.14 |
| Mock-backed resume upload | 5 | 40 | 13.17 | 28.36 | 370.54 |
| Mock-backed resume upload | 10 | 40 | 18.90 | 24.64 | 516.56 |
| Mock-backed resume upload | 25 | 40 | 39.40 | 41.31 | 490.10 |
| Mock-backed resume upload | 50 | 40 | 61.34 | 62.60 | 577.30 |

Across the sample, RSS ranged from 95.4 to 157.4 MiB; CPU time was 1,136.9 ms user and 116.1 ms system. This is not a production SLA or MongoDB/AI capacity result. No bottleneck supported a performance code change.

### Remaining external dependencies

- AI model owner: supply the compatible model, preprocessor, and same-run metadata with provenance and checksums from an out-of-band approved release record.
- ERP owner: supply API/auth/schema and student-identity mapping; current ERP refresh remains unavailable.
- Deployment owner: resolve Docker package-CDN network access and provide hosting, TLS, secret-management, backup, and workload targets.
- Main-branch proposal: teammate documentation describes a future API contract and main's frontend uses a mock API; neither constitutes approval to merge. No teammate branches were merged.
