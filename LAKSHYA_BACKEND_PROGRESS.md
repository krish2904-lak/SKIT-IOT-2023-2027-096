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

This session completed those gateway changes, added request/response validation and focused tests, and updated the API, setup, and architecture documentation. The branch-local FastAPI contract is `POST /api/v1/resume/parse` plus `POST /api/v1/recommend?explain=true`; no branch-local `/api/v1/resume/extract` or `/api/v1/recommend/from-resume` route was found. No teammate changes were merged.

**Completion scores**

- **Assigned work through the active Sprint 4:** 73.1% before this session → **99.0% after** (25.75/26 task points).
- **All six Form-2 sprints, including future Sprint 5–6 work:** 67.1% before → **86.6% after** (35.5/41 task points).
- Remaining non-completion is mainly live-service verification, the unavailable ERP connector, production model-artifact provisioning, and deployment/testing work scheduled for later sprints.

These are Form-2 task-completion scores, not an estimate of test coverage or production readiness. See the scoring method below.

## Scoring method

The 41 explicit Form-2 bullet responsibilities are equally weighted. Each task receives:

- **1.00** — implemented and verified by a relevant test or documented architecture contract.
- **0.75** — implemented, but not verified against a live external service.
- **0.50** — partial implementation or mock-only verification of a broader integration.
- **0.00** — not implemented or blocked by an unavailable external dependency.

The “before” column reflects the `lakshya` source state before this session's implementation and test execution. Per-sprint percent is earned points divided by the number of assigned bullets. The overall score includes future Sprint 5–6 tasks, so it is intentionally lower than the active-through-Sprint-4 score.

| Sprint | Assigned bullet tasks | Per-task points before → after (in Form-2 order) | Before | After | After % | Summary |
|---|---:|---|---:|---:|---:|---|
| 1 — Architecture | 4 | `1, 1, 1, 1` → `1, 1, 1, 1` | 4.00/4 | 4.00/4 | 100% | Architecture and communication boundaries documented; updated to match deployed code. |
| 2 — Data processing | 4 | `.75 × 4` → `1 × 4` | 3.00/4 | 4.00/4 | 100% | Profile validation and model mapping are in place; resume parser now receives trusted manual/ERP inputs. |
| 3 — Model API | 5 | `.75 × 5` → `1 × 5` | 3.75/5 | 5.00/5 | 100% | FastAPI request/response adapter, failure mapping, recommendation mapping and focused tests are verified. |
| 4 — Resume integration | 13 | `.75, .75, .75, .75, .75, .5, .25, .5, .75, .5, .75, .75, .5` → `1 × 12, .75` | 8.25/13 | 12.75/13 | 98.1% | Gateway integration and mock-backed end-to-end flow are tested; a live FastAPI call was not available. |
| 5 — Express/FastAPI/Mongo integration | 8 | `.75, .75, .75, .75, 0, .75, .75, .5` → same | 5.00/8 | 5.00/8 | 62.5% | Gateway, persistence and frontend wiring exist; no live Mongo/ERP integration verification. Future sprint. |
| 6 — Testing/deployment | 7 | `.75, .5, .5, .5, .5, 0, .75` → `1, .5, .5, .75, 1, 0, 1` | 3.50/7 | 4.75/7 | 67.9% | Backend and safe AI/resume tests run; live database, deployment, and full model-inference tests remain. Future sprint. |
| **Total** | **41** |  | **27.50/41** | **35.50/41** | **86.6%** | **8.00 task points gained in this session.** |

Sprint 4's 0.25-point remainder is the live FastAPI integration check. For overall project readiness, the ERP integration, live MongoDB verification, inference artifact, deployment configuration, and full service tests remain blockers or future work.

## Backend module status

| Backend module | Status | Evidence | Remaining work | Priority |
|---|---|---|---|---|
| Architecture and folder structure | Completed | `backend/src/{config,controllers,middleware,models,routes,services}`; updated `docs/backend-architecture.md` | Keep architecture and service contracts synchronized as ERP is added. | P2 |
| Express API routing | Partially completed | Route files under `backend/src/routes/`; profile, recommendations, history, and health routes exist. | Direct tests for every read/detail route and live health check. | P1 |
| MongoDB configuration and connectivity | Implemented but not live-tested | `backend/src/config/database.js`, `backend/src/server.js`, `.env.example` | Connect to a disposable/approved Mongo instance and test connection loss/recovery. | P1 |
| Models and relationships | Partially completed | Mongoose models for profiles, ERP records, resumes, recommendations; profile-scoped reads. | Live persistence verification and approved ERP mapping. | P1 |
| Database migrations | Not applicable to current implementation | Mongoose schemas/indexes are used; no migration framework/files were found. | Add versioned migration tooling only if schema evolution requires it. | P3 |
| Registration/password hashing | Not applicable to current auth boundary | No local account/password routes; external token issuer is expected. | Integrate the approved identity provider if standalone registration is required. | P1 |
| JWT authentication/authorization | Implemented; provider integration pending | `backend/src/middleware/authenticate.js`; bearer auth test passes. | Configure issuer/secret securely in deployment and test with real issued tokens. | P1 |
| Recommendation engine/LLM/vector database | Existing model gateway implemented; model owned by AI team | Express adapter calls FastAPI; AI service owns Random Forest/SHAP/resume parsing. No vector database is part of this design. | Provision approved model artifact; do not retrain/replace without model-owner approval. | P0 |
| Resume processing | Implemented and locally tested | `parseResume`, `uploadResume`; PDF/DOCX limits, multipart forwarding, response validation, transient feature map. | Verify real local Express-to-FastAPI call. | P1 |
| Request validation and error handling | Implemented and tested for changed paths | `validateProfileBody`, `parseResume`, `errorHandler`; validation, timeout, malformed-response tests pass. | Expand DB and all-route failure tests. | P2 |
| Logging and monitoring | Partial | Morgan request logging and server/error logs exist. | Structured logs, metrics, tracing, alerts, and privacy review. | P2 |
| Environment configuration | Implemented | `backend/src/config/env.js`, `backend/.env.example`; URL and timeout bounds are checked. | Populate managed production secrets and service URLs. | P1 |
| API documentation/Swagger | Partial | Express routes documented in `docs/API_CONTRACT.md`; FastAPI provides OpenAPI docs. | Add Express OpenAPI if required by frontend/institution. | P2 |
| Automated testing | Partial but improved | 11 backend tests and 26 selected AI/resume tests passed; most service boundaries are mocked. | Live DB/FastAPI integration, remaining Express route tests, and controlled inference tests. | P1 |
| Docker/deployment | Not started | No Dockerfile or Compose configuration found. | Select target platform and add reproducible deployment configuration. | P2 |
| Backup/recovery | Not started | No database backup/restore runbook or configuration found. | Implement and test backups/restores for the selected Mongo service. | P2 |
| Performance/scalability | Not verified | No load/latency test executed. | Define workload targets and run measured load tests after deployment baseline exists. | P3 |
| Production readiness | Blocked | ERP, model artifact, live database, auth issuer, deployment, and security audit work remain. | Resolve P0/P1 dependencies and complete release acceptance checks. | P0 |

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
- MongoDB persistence and Mongoose models exist for profiles, ERP records, resumes, and recommendations; this session did not connect to a live database or run database integration tests.
- Frontend calls the Express API through [frontend/src/api/client.ts](frontend/src/api/client.ts); the Vite production bundle builds. Full TypeScript project build currently fails on pre-existing missing Node type declarations in `taxonomy.test.ts`.
- Resume and recommendation persistence are covered with mocked model operations; this is not evidence of live MongoDB connectivity.
- No approved ERP API/credentials are configured. `POST /api/profile/erp` deliberately returns `503 SERVICE_UNAVAILABLE`; no ERP data was fabricated.
- Common response/error middleware and service URL environment configuration are implemented.

### Sprint 6 — Backend testing and deployment (future sprint)

**Status: Partially implemented (67.9%, 4.75/7).**

- Backend route/service tests passed in this session (11/11).
- Selected AI preprocessing, resume parsing/extraction, and mapping tests passed (26/26).
- Live MongoDB, live FastAPI recommendation inference, deployment, backup/restore, performance/load, and end-to-end production tests were not run.
- No Dockerfile or Compose configuration was found.
- API/setup/architecture documentation was updated. Deployment-specific instructions still depend on service credentials, model artifact, and ERP contract.

## API endpoint audit

### Express gateway

All student routes below require a valid external bearer token; health is public. Tests described here use local in-process HTTP and mocked Mongo/FastAPI dependencies unless explicitly stated.

| Method and route | Purpose | Status / test status | Frontend integration | Notes |
|---|---|---|---|---|
| `GET /api/health` | Liveness and Mongo readiness | Implemented; not live-tested in this session | Used by backend operations, not a student screen | Requires MongoDB readiness. |
| `GET /api/profile` | Return caller profile, linked ERP and resume metadata | Implemented; no direct HTTP test in this session | Integrated through `studentApi` | Reads only records scoped to the caller. |
| `PUT /api/profile` | Create/update editable profile | Implemented; validation/provenance tests pass | Integrated | Browser cannot set trusted ERP/resume provenance. |
| `POST /api/profile/erp` | Request ERP refresh | Implemented as blocked response | Integrated as API surface | Always returns `503` until an approved connector exists. |
| `POST /api/profile/resume` | Upload, parse, and store resume metadata | Implemented; local route test passes against mocked FastAPI/Mongo | Integrated via `studentApi.uploadResume` | PDF/DOCX, max 5 MiB, in-memory bytes; map only returned during upload. |
| `GET /api/recommendations` | List caller's recommendations | Implemented; not directly tested this session | Integrated | Pagination and category filtering. |
| `POST /api/recommendations` | Generate and persist recommendations | Implemented; local route test passes with mocked FastAPI/Mongo | Integrated | Requires a trusted linked ERP snapshot. |
| `GET /api/recommendations/:id` | Get owned recommendation | Implemented; not directly tested this session | Integrated | Ownership enforced. |
| `GET /api/recommendations/:id/explanation` | Get stored explanation | Implemented; not directly tested this session | Integrated | SHAP data is stored in recommendation output. |
| `GET /api/recommendations/:id/roadmap` | Get stored roadmap | Implemented; not directly tested this session | Integrated | Roadmap depends on model catalog output. |
| `GET /api/history` | Paginated run history | Implemented; controller test passes | Integrated | One highest-ranked summary per run. |

The route declarations are in [backend/src/routes/profile.routes.js](backend/src/routes/profile.routes.js#L27), [recommendation.routes.js](backend/src/routes/recommendation.routes.js#L8), [history.routes.js](backend/src/routes/history.routes.js#L8), and [health.routes.js](backend/src/routes/health.routes.js#L6).

### Internal FastAPI service on this branch

| Method and route | Purpose | Branch-local status | Gateway use / test status |
|---|---|---|---|
| `GET /health` | AI service liveness | Implemented | Not live-called in this session. |
| `GET /api/v1/model-info` | Model metadata/status | Implemented | Not used by gateway. |
| `GET /api/v1/tech-stacks` | Stack catalog | Implemented | Not used by gateway. |
| `POST /api/v1/recommend` | Top-K recommendations; `?explain=true` adds SHAP | Implemented | Gateway calls the explain variant; backend mock tests pass. Live inference not run. |
| `POST /api/v1/recommend/explain` | Recommendation alias with explanations | Implemented | Not called by gateway. |
| `POST /api/v1/explain` | Dedicated explanation | Implemented | Not called by gateway. |
| `GET /api/v1/explain/global-importance` | Global feature importance | Implemented | Not called by gateway. |
| `POST /api/v1/resume/parse` | PDF/DOCX extraction, manual merge, 48-feature mapping | Implemented | Gateway calls this route; parser/extractor/mapper unit tests pass, but no live HTTP call from Express was made. |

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
| `npm test --prefix backend` | **11 passed, 0 failed, 0 skipped** | Node test suite, including authenticated route flows with mocked persistence/upstream calls. |
| `PYTHONPATH=ai-service python -m pytest -q tests/test_resume_extraction_and_mapping.py tests/test_preprocessing.py tests/test_dataset_schema.py tests/test_resume_parser.py` | **26 passed** | Selected AI/resume/schema tests. Test-only `reportlab` was installed in a temporary venv because it is not declared in the repository requirements. |
| `cd frontend && ./node_modules/.bin/vite build` | **Passed** | Vite application bundle built successfully. |
| Focused TypeScript check of `frontend/src/api/client.ts` | **Passed** | Isolated check of the changed API client type. |
| `npm run build --prefix frontend` | **Failed before Vite build** | Existing `taxonomy.test.ts` imports `node:assert/strict` and `node:test`, but frontend TypeScript config lacks Node type declarations (`TS2591`). No unrelated package/config change was made. |
| `git diff --check` | **Passed** | No whitespace errors. |

The full AI inference/API suite was intentionally not run: `model/saved_models/rf_tech_stack_model.joblib` is absent, and [TechStackPredictor._load_artifacts](model/recommendation/predictor.py#L49) auto-trains when it is missing. Avoiding an unrequested model training run preserves the instruction to reuse, not retrain, the trained model. No live MongoDB, FastAPI server, ERP, or external identity provider was available or contacted.

## Technical blockers and production readiness

1. **ERP connector absent:** recommendations require an already-linked trusted ERP record. `POST /api/profile/erp` returns `503`; no data or connector was fabricated.
2. **Model artifact not provisioned on this branch:** no serialized `rf_tech_stack_model.joblib` was present. A recommendation request may trigger training automatically; supply the approved artifact or have the model owner authorize a controlled build before live inference tests.
3. **Live infrastructure not verified:** no MongoDB/ERP/token issuer/FastAPI integration was exercised end-to-end.
4. **Frontend typecheck issue:** full `npm run build` fails on missing Node test type declarations, although the app bundle and changed client type check pass.
5. **Deployment controls absent:** no Docker/Compose file, backup/restore runbook, load test, or production observability setup was found.
6. **Security/package maintenance:** `npm ci` reported high-severity audit findings in existing lockfiles. No automatic audit fix was run; review and remediate deliberately in a separate dependency-security task.

**Readiness:** local backend integration is functional under mocked services; production readiness is **not established** until the external ERP/identity/model/database and deployment dependencies are resolved.

## Prioritized remaining roadmap

| Priority / task | Why required | Files / components | Dependencies | Estimate | Expected outcome and acceptance criteria |
|---|---|---|---|---:|---|
| **P0 — Provision approved Random Forest artifact** | Live recommendation calls currently cannot be verified without risking automatic training. | `model/saved_models/`; model deployment configuration | AI/model owner supplies approved compatible model, preprocessor, metadata | 0.5–1 day | Service loads the approved artifacts without training; `/health` and `/api/v1/model-info` are ready; one recommendation smoke test runs against a controlled profile. |
| **P0 — Obtain trusted ERP integration contract** | Recommendation generation requires authoritative academic data; current refresh endpoint returns `503`. | `backend/src/controllers/profile.controller.js`, `backend/src/routes/profile.routes.js`, `backend/src/models/ERPRecord.js`; add ERP adapter only after contract approval | Institution API/schema, credentials, field mappings, consent/security approval | 2–4 days after access | Authenticated sync stores only validated records scoped to a profile; source and sync status are auditable; errors never create synthetic ERP data; recommendation flow uses the newly linked record. |
| **P1 — Verify live MongoDB persistence and failure handling** | Current tests mock Mongoose operations; actual connectivity, indexes, and database failure behavior remain unverified. | `backend/src/config/database.js`, `backend/src/models/`, `backend/test/` | Disposable test MongoDB or approved local instance | 1 day | Integration tests create/read/update/delete only test-owned records, verify ownership/index behavior, and assert connection/database errors map to safe API errors. |
| **P1 — Run Express ↔ FastAPI resume integration test** | Current HTTP route test mocks FastAPI; parser/unit tests run separately. | `backend/test/api.test.js`, optional test harness under `backend/test/` | FastAPI parser dependencies; no model artifact needed for resume parsing; no external LLM key required with deterministic fallback | 0.5–1 day | A real local FastAPI `/resume/parse` call receives multipart `file` and `manual_profile`, returns a valid 48-key map, and leaves no file bytes or feature map in MongoDB. |
| **P1 — Repair frontend full typecheck** | `npm run build` currently fails due Node test imports without Node type definitions. | `frontend/package.json`, lockfile, `frontend/tsconfig.app.json` | Dependency/config approval | 0.25 day | `npm run build` completes TypeScript and Vite stages without errors; existing tests remain included as intended. |
| **P2 — Complete deployment, monitoring, and recovery** | No container deployment, backup/restore, operational metrics, or load test is present. | Add deployment configuration and runbooks after target platform is selected; backend startup/health config | Hosting platform, secrets management, database backup target, traffic expectations | 2–4 days | Reproducible deployment, managed secrets, health/readiness probes, tested backup restore, structured operational metrics, and documented load-test baseline. |
| **P3 — Confirm project-requirements feature scope** | Current recommendation input does not represent a student's project requirements. | API contract, recommendation request schema/adapter, model input only if approved | Product/mentor decision and compatible model feature contract | 1–3 days after decision | Either document student-only ranking as final scope or add a versioned, validated requirement input supported by the model; tests prove no unsupported field is silently ignored. |

## Technologies and working functionality

- **Node.js/Express:** browser-facing REST API, validation, authentication middleware, error responses, and FastAPI gateway.
- **MongoDB/Mongoose:** profile, linked ERP snapshot, resume metadata, and recommendation persistence; live database operations remain unverified.
- **FastAPI / scikit-learn Random Forest:** existing model service reused for ranking. Model ownership/training is outside Lakshya's backend contribution.
- **SHAP:** model explanation fields are passed through and mapped for frontend responses; no SHAP code was added in this session.
- **React/Vite frontend:** consumes the Express API; production bundle succeeds.
- **Current verified workflow:** mocked authenticated resume upload → FastAPI-contract multipart request → response validation → metadata persistence/linking → resume-aware recommendation input and SHAP response mapping.

## Mentor presentation summary

**Role:** Backend Development and System Integration.

**Completed:** Express architecture and APIs, externally issued JWT validation, student profile/ERP/resume/recommendation data models, recommendation service adapter, API error handling, frontend API integration, and the Sprint 4 resume gateway. This session added secure manual-profile forwarding, 48-feature response validation, manual-first recommendation merging, focused tests, and current API/architecture/progress documentation.

**Challenge and resolution:** Resume parsing could extract skills but the gateway did not send saved student data or validate/use the mapped feature response. The gateway now builds the parser input only from the authenticated profile and a profile-scoped ERP record, returns the validated feature map transiently, and keeps raw bytes/maps out of MongoDB. Manual skill/domain/count values take precedence during recommendations.

**Remaining:** approved ERP contract, model artifact provisioning, live Mongo/FastAPI checks, frontend TypeScript test-type fix, and deployment/recovery configuration. Current active Sprint 4 score: 99%; all-sprint Form-2 score: 86.6%. Sprint 5–6 work remains dependent on external services and deployment decisions.

### Two-minute Hinglish explanation

“Mera role F-096 project mein Backend Development aur System Integration ka hai. Maine Node.js aur Express par backend architecture, authenticated APIs, MongoDB ke data models, aur FastAPI recommendation service ke saath integration par kaam kiya. Backend frontend ke liye central gateway hai: yeh token validate karta hai, student profile aur trusted ERP record load karta hai, phir AI service ko required data bhejta hai.

Is session mein maine Sprint 4 resume integration complete ki. Ab resume upload ke waqt backend sirf authenticated student ka saved profile aur linked trusted ERP data FastAPI ko `manual_profile` ke roop mein bhejta hai. PDF aur DOCX files memory mein process hoti hain; raw resume bytes permanently save nahi hote. Backend AI response mein 48 mapped features validate karta hai, lekin unhe database mein store nahi karta. Recommendation ke time manual skills aur domains ko priority milti hai, aur resume se sirf missing information add hoti hai. SHAP explanation aur recommendation response frontend-compatible format mein return hote hain.

Backend suite mein 11 tests aur selected AI/resume suite mein 26 tests pass hue; frontend Vite bundle bhi build hua. Live MongoDB, ERP connector, aur deployed AI service available nahi the, isliye unka end-to-end test nahi kiya. ERP integration, approved model artifact, aur deployment/testing abhi remaining work hain. Form-2 ke active Sprint 4 tak meri completion 99% hai, aur future Sprint 5–6 mila kar overall score 86.6% hai.”

## Local execution commands

Set `MONGODB_URI`, a valid external-issuer `JWT_SECRET` (minimum 32 UTF-8 bytes), and `AI_SERVICE_URL` in the local, untracked `backend/.env`; never commit that file.

```bash
# Terminal 1 — FastAPI (from ai-service/)
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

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

The selected resume parser test imports `reportlab`, which is not listed in the repository's requirements files; install it in a development/test environment if it is missing. Do not call live recommendation inference until the approved serialized model artifact is provisioned, because the current predictor auto-trains when the artifact is absent.

## Git and scope notes

- Work was performed on `lakshya`; no merge, rebase, or push was done.
- Local `lakshya` was ahead of `origin/lakshya` by one prior report commit at audit start.
- A pre-existing working-tree deletion of `BACKEND_PROGRESS_REPORT.md` was preserved and excluded from staging. It is not part of this report or the implementation.
- Current-session code and test commit: `337b922` (`feat(backend): complete resume processing gateway`).
