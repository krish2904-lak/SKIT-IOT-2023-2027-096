# Lakshya Jain — F-096 Backend Progress Report

| Field | Value |
|---|---|
| Project | AI Based Student Tech-Stack Recommendation with ERP Integration |
| Project ID | F-096 |
| Role | Backend Development and System Integration |
| Audit date | 3 December 2026 |
| Branch | `lakshya` |
| Repository | `krish2904-lak/SKIT-IOT-2023-2027-096` |

## Executive summary

The Express gateway, authenticated profile APIs, MongoDB models, FastAPI recommendation adapter, frontend API client, and resume upload route were already present on `lakshya`. The main Sprint 4 integration gaps were that the gateway did not send the saved manual profile to FastAPI, discarded the 48-feature map, and recommendation input allowed conflicting resume skills/counts to override or duplicate manual data.

The prior implementation session completed those gateway changes, added request/response validation and focused tests, and updated the API, setup, and architecture documentation. This session verified a real HTTP resume workflow through Express, FastAPI, and an isolated MongoDB, including manual-skill precedence. The branch-local FastAPI contract is `POST /api/v1/resume/parse` plus `POST /api/v1/recommend?explain=true`; no branch-local `/api/v1/resume/extract` or `/api/v1/recommend/from-resume` route was found. No teammate changes were merged.

**Completion scores**

- **Assigned work through the active Sprint 4:** **99.0%**, unchanged from the previous report (25.75/26 task points).
- **All six Form-2 sprints, including future Sprint 5–6 work:** **86.6%**, unchanged from the previous report (35.5/41 task points).
- This session increased verification evidence but did not change assigned feature implementation. ERP-backed recommendations, the approved model artifact, SHAP inference, and deployment remain unverified or blocked.

These are Form-2 task-completion scores, not an estimate of test coverage or production readiness. See the scoring method below.

## Scoring method

The 41 explicit Form-2 bullet responsibilities are equally weighted. Each task receives:

- **1.00** — implemented and verified by a relevant test or documented architecture contract.
- **0.75** — implemented, but not verified against a live external service.
- **0.50** — partial implementation or mock-only verification of a broader integration.
- **0.00** — not implemented or blocked by an unavailable external dependency.

The historical baseline below is the score before the prior session's implementation; the current score is the same task-completion score reported at the end of that prior session. This session added live verification evidence but no new task implementation, so the task-completion percentages do not increase. Per-sprint percent is earned points divided by the number of assigned bullets. The overall score includes future Sprint 5–6 tasks, so it is intentionally lower than the active-through-Sprint-4 score.

| Sprint | Assigned bullet tasks | Per-task points: historical baseline → previous report/current (Form-2 order) | Historical | Current | Current % | Summary |
|---|---:|---|---:|---:|---:|---|
| 1 — Architecture | 4 | `1, 1, 1, 1` → `1, 1, 1, 1` | 4.00/4 | 4.00/4 | 100% | Architecture and communication boundaries documented; updated to match deployed code. |
| 2 — Data processing | 4 | `.75 × 4` → `1 × 4` | 3.00/4 | 4.00/4 | 100% | Profile validation and model mapping are in place; resume parser receives trusted manual/ERP inputs. |
| 3 — Model API | 5 | `.75 × 5` → `1 × 5` | 3.75/5 | 5.00/5 | 100% | Gateway adapter and error mapping are tested; live model inference remains blocked by missing artifact/ERP. |
| 4 — Resume integration | 13 | `.75, .75, .75, .75, .75, .5, .25, .5, .75, .5, .75, .75, .5` → `1 × 12, .75` | 8.25/13 | 12.75/13 | 98.1% | Resume upload/parser path is live-tested; recommendation/SHAP with trusted ERP remains unverified. |
| 5 — Express/FastAPI/Mongo integration | 8 | `.75, .75, .75, .75, 0, .75, .75, .5` → same | 5.00/8 | 5.00/8 | 62.5% | Live Mongo profile/resume persistence and Express-to-FastAPI parsing verified; ERP/model/frontend browser integration remain. |
| 6 — Testing/deployment | 7 | `.75, .5, .5, .5, .5, 0, .75` → `1, .5, .5, .75, 1, 0, 1` | 3.50/7 | 4.75/7 | 67.9% | Backend APIs, live resume flow, and selected AI tests verified; live recommendation inference and deployment remain. |
| **Total** | **41** |  | **27.50/41** | **35.50/41** | **86.6%** | **Task implementation score unchanged this session; verification evidence strengthened.** |

Sprint 4's 0.25-point remainder reflects unverified AI recommendation/SHAP behavior with a real resume and trusted ERP record. The current live check closes the resume parse/upload path only. For overall project readiness, the ERP integration, approved inference artifact, recommendation/SHAP flow, deployment configuration, and full service tests remain blockers or future work.

## Backend module status

| Backend module | Status | Evidence | Remaining work | Priority |
|---|---|---|---|---|
| Architecture and folder structure | Completed | `backend/src/{config,controllers,middleware,models,routes,services}`; updated `docs/backend-architecture.md` | Keep architecture and service contracts synchronized as ERP is added. | P2 |
| Express API routing | Partially completed | Route files under `backend/src/routes/`; live `GET /api/health` returned 200; authenticated profile and resume routes exercised over HTTP. | Direct tests for every read/detail route and health behavior during DB loss. | P1 |
| MongoDB configuration and connectivity | Live-connected and smoke-tested | Isolated MongoDB 7 container; live profile create/read and resume metadata persistence were verified, then test DB/container removed. | Add repeatable failure/recovery and schema/index integration tests. | P1 |
| Models and relationships | Partially completed | Mongoose models for profiles, ERP records, resumes, recommendations; profile-scoped reads. | Live persistence verification and approved ERP mapping. | P1 |
| Database migrations | Not applicable to current implementation | Mongoose schemas/indexes are used; no migration framework/files were found. | Add versioned migration tooling only if schema evolution requires it. | P3 |
| Registration/password hashing | Not applicable to current auth boundary | No local account/password routes; external token issuer is expected. | Integrate the approved identity provider if standalone registration is required. | P1 |
| JWT authentication/authorization | Implemented; provider integration pending | `backend/src/middleware/authenticate.js`; bearer auth test passes. | Configure issuer/secret securely in deployment and test with real issued tokens. | P1 |
| Recommendation engine/LLM/vector database | Existing model gateway implemented; model owned by AI team | Express adapter calls FastAPI; AI service owns Random Forest/SHAP/resume parsing. No vector database is part of this design. | Provision approved model artifact; do not retrain/replace without model-owner approval. | P0 |
| Resume processing | Live integration-tested | `parseResume`, `uploadResume`; real multipart PDF upload traversed Express → FastAPI → isolated MongoDB; 48 features and manual-skill precedence verified. | Test corrupted DOCX/PDF and parser timeout against live service; model-backed recommendation still blocked. | P1 |
| Request validation and error handling | Implemented and tested for changed paths | `validateProfileBody`, `parseResume`, `errorHandler`; validation, timeout, malformed-response tests pass. | Expand DB and all-route failure tests. | P2 |
| Logging and monitoring | Partial | Morgan request logging and server/error logs exist. | Structured logs, metrics, tracing, alerts, and privacy review. | P2 |
| Environment configuration | Implemented | `backend/src/config/env.js`, `backend/.env.example`; URL and timeout bounds are checked. | Populate managed production secrets and service URLs. | P1 |
| API documentation/Swagger | Partial | Express routes documented in `docs/API_CONTRACT.md`; FastAPI provides OpenAPI docs. | Add Express OpenAPI if required by frontend/institution. | P2 |
| Automated testing | Partial but improved | 11 backend tests and 26 selected AI/resume tests passed; most service boundaries are mocked. | Live DB/FastAPI integration, remaining Express route tests, and controlled inference tests. | P1 |
| Docker/deployment | Not started | No Dockerfile or Compose configuration found. | Select target platform and add reproducible deployment configuration. | P2 |
| Backup/recovery | Not started | No database backup/restore runbook or configuration found. | Implement and test backups/restores for the selected Mongo service. | P2 |
| Performance/scalability | Not verified | No load/latency test executed. | Define workload targets and run measured load tests after deployment baseline exists. | P3 |
| Production readiness | Blocked | ERP, model artifact, trusted token issuer, deployment, recovery, and security audit work remain. | Resolve P0/P1 dependencies and complete release acceptance checks. | P0 |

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

**Status: Implemented and tested locally; live FastAPI verification remains.**

| Assigned work | Before | After | Evidence / result |
|---|---|---|---|
| Integrate resume processor and Express upload gateway | Partial | Complete | Existing authenticated `POST /api/profile/resume` route in [profile.routes.js](backend/src/routes/profile.routes.js#L27); controller loads caller profile and linked ERP data. |
| Support PDF/DOCX; validate type, size, and empty files | Implemented, untested | Complete | Multer memory upload and 5 MiB limit in [profile.routes.js](backend/src/routes/profile.routes.js#L10); gateway validation in [parseResume](backend/src/services/resume.service.js#L10); tests cover unsupported, empty, and oversized inputs. |
| Forward multipart correctly and process manual/student inputs | Partial | Complete | `file` and generated JSON `manual_profile` are forwarded to FastAPI; the profile is built from trusted records, not client multipart fields. See [resume.service.js](backend/src/services/resume.service.js#L32) and [profile.controller.js](backend/src/controllers/profile.controller.js#L214). |
| Validate and return mapped features | Partial | Complete | Gateway rejects a map unless it has exactly 48 finite values in `[0,1]`, validates `merged_profile`, and returns `mappedFeatures` in the upload response without persisting it. |
| Preserve manual data and integrate resume-based recommendations | Partial | Complete | Recommendation adapter deduplicates skill/domain values case-insensitively, gives manual values first priority, adds resume-only values, and uses positive manual counts before extracted counts: [recommendation.service.js](backend/src/services/recommendation.service.js#L20). |
| Return recommendations and SHAP explanations | Implemented, untested | Complete | Existing recommendation mapping persists model results and explanation metadata; test covers resume-backed input and SHAP mapping. |
| Handle parser failures and protect resume privacy | Partial | Implemented and tested | Timeout/unavailability and malformed upstream responses are mapped to errors; upload tests assert no raw buffer is persisted. File bytes and 48-feature map are not stored in MongoDB. |
| Document the contract and test the integration flow | Partial | Implemented; mock-tested | Updated [docs/API_CONTRACT.md](docs/API_CONTRACT.md), [backend/README.md](backend/README.md), and `backend/test/api.test.js`. The Express route test uses a mock FastAPI response; a live-service call remains unverified. |

The AI service's local parser returns `mapped_features` and `merged_profile` from `POST /api/v1/resume/parse` ([ai-service/app/main.py](ai-service/app/main.py#L257), [ai-service/app/resume/schemas.py](ai-service/app/resume/schemas.py#L25)). The current gateway validates the contract and exposes the feature map only in the upload response; parsed skills/domains/counts are the persisted data used later by recommendation generation.

### Sprint 5 — Node.js/Express–FastAPI integration (future sprint)

**Status: Partially implemented (62.5%, 5/8).**

- Express-to-FastAPI adapter and `AI_SERVICE_URL`/timeout configuration exist and are mock-tested.
- Live integration exercised Express against an isolated MongoDB 7 database and the actual FastAPI resume parser: profile create/read, bearer-token rejection, PDF upload, resume metadata persistence, feature map, and recommendation rejection without ERP.
- Frontend calls the Express API through [frontend/src/api/client.ts](frontend/src/api/client.ts); the Vite production bundle builds. Full TypeScript project build fails because Node types are excluded by the app tsconfig; `@types/node` is already declared.
- No approved ERP API/credentials are configured. `POST /api/profile/erp` deliberately returns `503 SERVICE_UNAVAILABLE`; no ERP data was fabricated.
- Common response/error middleware and service URL environment configuration are implemented.

### Sprint 6 — Backend testing and deployment (future sprint)

**Status: Partially implemented (67.9%, 4.75/7).**

- Backend route/service tests passed in this session (11/11).
- Selected AI preprocessing, resume parsing/extraction, and mapping tests passed (26/26).
- Live MongoDB profile/resume operations and the FastAPI resume parser were verified; live recommendation inference/SHAP, deployment, backup/restore, performance/load, and full frontend-to-backend browser tests were not run.
- No Dockerfile or Compose configuration was found.
- API/setup/architecture documentation was updated. Deployment-specific instructions still depend on service credentials, model artifact, and ERP contract.

## API endpoint audit

### Express gateway

All student routes below require a valid external bearer token; health is public. Tests described here use local in-process HTTP and mocked Mongo/FastAPI dependencies unless explicitly stated.

| Method and route | Purpose | Status / test status | Frontend integration | Notes |
|---|---|---|---|---|
| `GET /api/health` | Liveness and Mongo readiness | Live-tested: `200` with isolated MongoDB | Used by backend operations, not a student screen | Requires MongoDB readiness. |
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
| `GET /api/v1/model-info` | Model metadata/status | Implemented | Not used by gateway. |
| `GET /api/v1/tech-stacks` | Stack catalog | Implemented | Not used by gateway. |
| `POST /api/v1/recommend` | Top-K recommendations; `?explain=true` adds SHAP | Implemented | Gateway calls the explain variant; backend mock tests pass. Live inference not run. |
| `POST /api/v1/recommend/explain` | Recommendation alias with explanations | Implemented | Not called by gateway. |
| `POST /api/v1/explain` | Dedicated explanation | Implemented | Not called by gateway. |
| `GET /api/v1/explain/global-importance` | Global feature importance | Implemented | Not called by gateway. |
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
| `337b922` | This session: manual-profile multipart forwarding, strict feature-map/merged-profile validation, manual-first recommendation merge, resume integration tests, and frontend response typing. |

Commit `6c896c7` is a frontend taxonomy change and is excluded from backend completion. AI model/dataset/resume parser implementation in teammate commits is not counted as Lakshya's individual work. Git author configured as Lakshya Jain; no commits were made to another branch.

### Repository evidence and attribution caveats

- `REPO_CONTEXT.md` describes a different teammate role; the Form-2 responsibilities supplied for Lakshya and Lakshya-authored Git changes were used for this individual audit.
- Root `README.md` and `PROGRESS.md` contain team-level sprint/model claims. Their historical “95 passing tests” statement was not independently confirmed as a full-suite result in this session; the executed results are the 11 backend tests and 26 selected AI/resume tests listed below.
- `backend/scripts/seed.js` provisions synthetic development data. It is not a trusted ERP connector or evidence of live institutional data.
- Existing `weekly_reports/` content is team Form-3 PDF reporting through October 2026. This session added a Lakshya-specific weekly report without replacing or deleting those files.
- The fetched `origin/main` includes teammate AI/resume work, notably commit `d6783d1`; it is not part of local `lakshya` and was neither merged nor attributed to Lakshya.

## Verification results

| Command | Result | Scope and caveats |
|---|---|---|
| `npm test --prefix backend` | **11 passed, 0 failed, 0 skipped** | Node suite; upstream FastAPI and Mongoose route dependencies are mocked. |
| `PYTHONPATH=ai-service python -m pytest -q tests/test_resume_extraction_and_mapping.py tests/test_preprocessing.py tests/test_dataset_schema.py tests/test_resume_parser.py` | **26 passed** | Selected AI/resume/schema tests. Test-only `reportlab` was installed in a temporary venv because it is not declared in the repository requirements. |
| Live isolated-stack workflow | **Passed** | Temporary MongoDB 7 on port 27018, actual Express server on 5000 and FastAPI with lifespan disabled on 8000. Verified FastAPI/Express health, unauthenticated 401, authenticated profile create/read, actual PDF upload and parser response, 48 finite normalized values, manual Python beginner precedence (`skill_python=0.3333`) over extracted Python, and Mongo persisted metadata without raw bytes or mapped features. Temporary test records/database were removed with the container. |
| Live recommendation request | **Correctly blocked: 422** | Test profile had no trusted ERP record. The trained model was not invoked. |
| `cd frontend && ./node_modules/.bin/vite build` | **Passed** | Vite application bundle built successfully. |
| Focused TypeScript check of `frontend/src/api/client.ts` | **Passed** | Isolated check of the changed API client type. |
| `npm run build --prefix frontend` | **Failed before Vite build** | `@types/node` is installed/declared, but `frontend/tsconfig.app.json` includes only `"vite/client"` in `compilerOptions.types`, causing `TS2591` for `node:assert/strict` and `node:test`. No teammate-owned frontend config was changed. |
| `git diff --check` | **Passed** | No whitespace errors. |

Automated tests: **37 passed, 0 failed, 0 skipped** across the 11 backend tests and 26 selected AI/resume tests. Live checks were a separate manual integration run (not added to automated test counts). A live recommendation/SHAP test was intentionally not run: `model/saved_models/rf_tech_stack_model.joblib` is absent, and [TechStackPredictor._load_artifacts](model/recommendation/predictor.py#L49) auto-trains if it is missing. FastAPI was run with lifespan disabled for resume parsing so model warm-up could not trigger training. No live ERP or external identity provider was contacted.

## Technical blockers and production readiness

1. **Model artifact not provisioned:** repository searches across local refs and fetched `origin/{lakshya,main,nishant}` found no serialized artifact; `git lfs ls-files` is empty and no `.gitattributes` is present. `model/saved_models/` contains only `.gitkeep`, `evaluation_metrics.json`, and `model_metadata.json`. The metadata records `RandomForestClassifier`, version `1.0.0-rf`, 48 features, 7 classes, and a 2026-10-22 training timestamp; these metrics/metadata do not contain a runnable model.
2. **ERP connector absent:** recommendations require an already-linked trusted ERP record. `POST /api/profile/erp` returns `503`; no data or connector was fabricated.
3. **Live recommendation/SHAP not verified:** the recommendation endpoint correctly returned 422 because the test profile had no trusted ERP snapshot. We did not call FastAPI recommendation or SHAP endpoints, avoiding the predictor's automatic-training behavior when artifacts are missing.
4. **Frontend typecheck issue:** `@types/node` is already declared in the frontend dev dependencies, but [frontend/tsconfig.app.json](frontend/tsconfig.app.json) sets `types` to only `["vite/client"]`, excluding Node modules referenced by `taxonomy.test.ts`. The smallest fix is adding `"node"` to that `types` list; this is a teammate-owned frontend config, so it was not modified without approval.
5. **Deployment controls absent:** no Docker/Compose file, backup/restore runbook, load test, or production observability setup was found.
6. **Security/package maintenance:** `npm ci` reported high-severity audit findings in existing lockfiles. No automatic audit fix was run; review and remediate deliberately in a separate dependency-security task.

**Readiness:** the local resume path is live-verified against FastAPI and MongoDB. Full recommendation/SHAP and production readiness are **not established** until the approved model artifact, ERP/identity integration, and deployment/recovery dependencies are resolved.

### Security and operations review

- **Authentication:** Express enforces HS256, minimum 32-byte shared secret, 15-minute token age, and bounded non-empty `sub`; authenticated profile/resume flows and missing-token denial were exercised. `iss`/`aud` checks cannot be added safely until the external identity issuer's approved values are supplied.
- **Authorization:** profile and ERP lookups use the authenticated subject/profile relationship. The live test used a unique synthetic subject and removed its test records.
- **CORS:** Express uses the configured origin allowlist (`CORS_ORIGINS`). Production must set the exact approved frontend origins. FastAPI currently has wildcard CORS with credentials enabled in AI-owned [ai-service/app/main.py](ai-service/app/main.py#L50); keep that service private/internal and ask the AI-service owner to restrict CORS before exposing it directly.
- **Uploads:** one in-memory file, 5 MiB limit, PDF/DOCX MIME allowlist, extension/MIME match and parser validation. Raw bytes are not retained. Corrupt-file behavior is covered in parser unit tests, but not in the live gateway test.
- **Timeouts and errors:** FastAPI client timeout is configured (10 seconds by default); MongoDB server selection has a 5-second bound. Upstream timeouts/invalid responses map to service/gateway errors. DB connection failure/recovery behavior was not fault-injected.
- **Logging:** Express request logging does not log request bodies; application errors avoid returning stack traces/secrets. Review access-log retention and production log redaction before launch.
- **Readiness:** `/api/health` reports Mongo readiness; it does not assert FastAPI/model readiness. AI `/health` is separate and currently reports service liveness only.
- **Package security:** install audit output reported high-severity findings in existing dependency trees. No automatic package updates were applied; review exact advisories and compatible fixes with maintainers.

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
| **P0 — Provision approved Random Forest artifact** | Live recommendation calls currently cannot be verified without risking automatic training. | `model/saved_models/`; model deployment configuration | AI/model owner supplies approved compatible model, preprocessor, metadata | 0.5–1 day | Service loads the approved artifacts without training; `/health` and `/api/v1/model-info` are ready; one recommendation smoke test runs against a controlled profile. |
| **P0 — Obtain trusted ERP integration contract** | Recommendation generation requires authoritative academic data; current refresh endpoint returns `503`. | `backend/src/controllers/profile.controller.js`, `backend/src/routes/profile.routes.js`, `backend/src/models/ERPRecord.js`; add ERP adapter only after contract approval | Institution API/schema, credentials, field mappings, consent/security approval | 2–4 days after access | Authenticated sync stores only validated records scoped to a profile; source and sync status are auditable; errors never create synthetic ERP data; recommendation flow uses the newly linked record. |
| **P1 — Expand MongoDB failure/recovery tests** | Profile/resume create/read succeeded on isolated MongoDB, but failure/recovery, index and ownership cases remain untested against Mongo. | `backend/src/config/database.js`, `backend/src/models/`, `backend/test/` | Disposable test MongoDB | 0.5–1 day | Repeatable tests cover connection loss, persistence constraints, profile ownership and safe DB error responses. |
| **P1 — Make live resume integration repeatable** | One full local Express-to-FastAPI resume flow passed manually; that test is not a committed automated integration test. | Add an opt-in test under `backend/test/` only if maintainers approve test-service conventions | Test MongoDB, FastAPI resume dependencies; no model artifact required | 0.5 day | An explicitly enabled local integration test verifies multipart forwarding, 48 finite normalized values, manual precedence, and no raw bytes/feature map persisted. |
| **P1 — Repair frontend full typecheck** | `npm run build` fails because Node types are excluded by TypeScript configuration (not absent from dependencies). | `frontend/tsconfig.app.json` | Frontend maintainer approval; teammate-owned file | 0.1 day | Add `"node"` to `compilerOptions.types`, then `npm run build` completes TypeScript and Vite stages. |
| **P2 — Complete deployment, monitoring, and recovery** | No container deployment, backup/restore, operational metrics, or load test is present. | Add deployment configuration and runbooks after target platform is selected; backend startup/health config | Hosting platform, secrets management, database backup target, traffic expectations | 2–4 days | Reproducible deployment, managed secrets, health/readiness probes, tested backup restore, structured operational metrics, and documented load-test baseline. |
| **P3 — Confirm project-requirements feature scope** | Current recommendation input does not represent a student's project requirements. | API contract, recommendation request schema/adapter, model input only if approved | Product/mentor decision and compatible model feature contract | 1–3 days after decision | Either document student-only ranking as final scope or add a versioned, validated requirement input supported by the model; tests prove no unsupported field is silently ignored. |

## Technologies and working functionality

- **Node.js/Express:** browser-facing REST API, validation, authentication middleware, error responses, and FastAPI gateway.
- **MongoDB/Mongoose:** profile, linked ERP snapshot, resume metadata, and recommendation persistence; isolated profile/resume create/read operations were live-tested, while production database and failure recovery remain unverified.
- **FastAPI / scikit-learn Random Forest:** existing model service reused for ranking. Model ownership/training is outside Lakshya's backend contribution.
- **SHAP:** model explanation fields are passed through and mapped for frontend responses; no SHAP code was added in this session.
- **React/Vite frontend:** consumes the Express API; production bundle succeeds.
- **Current verified workflow:** authenticated profile creation/retrieval → actual in-memory PDF upload → Express multipart proxy → FastAPI parser/manual merge → validated 48-feature result → Mongo resume metadata persistence/linking. The recommendation adapter and SHAP response mapping remain separately covered by mocked tests; model inference was not live-tested.

## Mentor presentation summary

**Role:** Backend Development and System Integration.

**Completed:** Express architecture and APIs, externally issued JWT validation, student profile/ERP/resume/recommendation data models, recommendation service adapter, API error handling, frontend API integration, and the Sprint 4 resume gateway. The previous implementation session added secure manual-profile forwarding, 48-feature response validation, and manual-first recommendation merging. This session verified profile CRUD, authentication rejection, health, and a real Express-to-FastAPI-to-Mongo resume upload in isolated services.

**Challenge and resolution:** Resume parsing could extract skills but the gateway did not send saved student data or validate/use the mapped feature response. The gateway now builds the parser input only from the authenticated profile and a profile-scoped ERP record, returns the validated feature map transiently, and keeps raw bytes/maps out of MongoDB. Manual skill/domain/count values take precedence during recommendations.

**Remaining:** approved ERP contract, model artifact provisioning, live recommendation/SHAP inference, frontend TypeScript config approval, and deployment/recovery configuration. Current active Sprint 4 score: 99%; all-sprint Form-2 score: 86.6%. Sprint 5–6 work remains dependent on external services and deployment decisions.

### Two-minute Hinglish explanation

“Mera role F-096 project mein Backend Development aur System Integration ka hai. Maine Node.js aur Express par backend architecture, authenticated APIs, MongoDB ke data models, aur FastAPI recommendation service ke saath integration par kaam kiya. Backend frontend ke liye central gateway hai: yeh token validate karta hai, student profile aur trusted ERP record load karta hai, phir AI service ko required data bhejta hai.

Is session mein maine Sprint 4 resume integration complete ki. Ab resume upload ke waqt backend sirf authenticated student ka saved profile aur linked trusted ERP data FastAPI ko `manual_profile` ke roop mein bhejta hai. PDF aur DOCX files memory mein process hoti hain; raw resume bytes permanently save nahi hote. Backend AI response mein 48 mapped features validate karta hai, lekin unhe database mein store nahi karta. Recommendation ke time manual skills aur domains ko priority milti hai, aur resume se sirf missing information add hoti hai. SHAP explanation aur recommendation response frontend-compatible format mein return hote hain.

Backend suite mein 11 tests aur selected AI/resume suite mein 26 tests pass hue. Maine isolated MongoDB aur actual FastAPI parser ke saath resume-upload path live test kiya; 48 features aur manual Python skill precedence verify hui. Lekin ERP connector aur approved model artifact available nahi the, isliye live recommendation aur SHAP test nahi kiya. ERP integration, model artifact, aur deployment/testing abhi remaining work hain. Form-2 ke active Sprint 4 tak meri completion 99% hai, aur future Sprint 5–6 mila kar 86.6% hai.”

## Local execution commands

Set `MONGODB_URI`, a valid external-issuer `JWT_SECRET` (minimum 32 UTF-8 bytes), and `AI_SERVICE_URL` in the local, untracked `backend/.env`; never commit that file.

```bash
# Terminal 1 — resume-parser-only check while the model artifact is missing (from repository root)
# Disables lifespan warm-up; do not call recommendation endpoints without an approved model.
python -m pip install -r requirements.txt
python -m uvicorn --app-dir ai-service app.main:app --lifespan off --host 127.0.0.1 --port 8000

# Terminal 2 — Express (from backend/)
npm ci
npm run dev

# Backend tests (from repository root)
npm test --prefix backend

# Safe selected AI/resume tests (from repository root)
PYTHONPATH=ai-service python -m pytest -q \
  tests/test_resume_extraction_and_mapping.py \
  tests/test_preprocessing.py \
  tests/test_dataset_schema.py \
  tests/test_resume_parser.py
```

The selected resume parser test imports `reportlab`, which is not listed in the repository's requirements files; install it in a development/test environment if it is missing. Normal FastAPI lifespan warm-up calls the predictor and can trigger training when the model artifact is absent. Use the `--lifespan off` command only for resume-parser checks; do not call recommendation or SHAP endpoints until the approved serialized model artifact is provisioned.

## Git and scope notes

- Work was performed on `lakshya`; no merge, rebase, or push was done.
- At the start of this verification session, local `lakshya` was three commits ahead of `origin/lakshya`; no push was performed.
- A pre-existing working-tree deletion of `BACKEND_PROGRESS_REPORT.md` was preserved and excluded from staging. It is not part of this report or the implementation.
- The resume gateway implementation was committed previously as `337b922` (`feat(backend): complete resume processing gateway`). This session's changes are verification/report updates only; no application source code changed.
