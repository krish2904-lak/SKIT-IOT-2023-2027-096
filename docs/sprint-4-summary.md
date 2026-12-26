# Sprint 4 Close-Out Summary — AI/ML Core & FastAPI Backend (Track: Nishant Kumawat)

**Project:** F-096 — AI Based Tech-Stack Recommendation with ERP Integration (`SKIT-IOT-2023-2027-096`)  
**Sprint Window:** 01/11/2026 – 02/01/2027  
**Author:** Nishant Kumawat (Team Lead — AI/ML Core & Backend Integration)  
**Close-Out Date:** 26 December 2026  

---

## 1. Sprint 4 Deliverables Completed

1. **TreeSHAP Explainability Engine (`model/explainability/`)**
   - Singleton `ShapExplainer` (`shap_explainer.py`) wrapping `shap.TreeExplainer` with multi-class tensor normalization and additivity checks ($\le 10^{-4}$ tolerance).
   - Human-readable 48-feature label map (`labels.py`), plain-English explanation summaries, bridgeable gap remedies, and learning prerequisites.
   - Exposed via `POST /api/v1/recommend?explain=true`, `POST /api/v1/recommend/explain`, `POST /api/v1/explain`, and `GET /api/v1/explain/global-importance`.
   - Contract documented in [`docs/explainability-api-contract.md`](explainability-api-contract.md).

2. **Resume Extraction & Competency Mapping (`model/resume/` & `ai-service/`)**
   - In-memory ingestion for pasted text, `.txt`, `.pdf` (`pypdf==6.20.1`), and `.docx` (`python-docx==1.2.0`) with strict `5 MB` file-size enforcement (`413`), media type validation (`415`), empty/corrupt detection (`422`), zero disk persistence, and PII-safe logging.
   - Canonical skills & domain taxonomy ([`model/resume/skills_taxonomy.json`](../model/resume/skills_taxonomy.json)) mapping 31 skills, 7 interest domains, and colloquial aliases (e.g., `node`/`nodejs`/`node.js`, `k8s`/`kubernetes`) to the 48-feature schema.
   - `ResumeExtractor` interface with offline deterministic `RuleBasedExtractor` (default) and optional `LLMExtractor` (active only when an env var such as `GEMINI_API_KEY` or `LLM_API_KEY` is configured; validates strict JSON via Pydantic and falls back automatically to `RuleBasedExtractor` on any error).
   - `ResumeFeatureMapper` enforcing the **"Manual Wins" Precedence Rule** (student form inputs supersede resume values; missing fields use training pipeline defaults) with per-field confidence scores `[0.0, 1.0]`.
   - Additive endpoints `POST /api/v1/resume/extract` and `POST /api/v1/recommend/from-resume` (preserving legacy `POST /api/v1/resume/parse`), documented in [`docs/resume-extraction-api-contract.md`](resume-extraction-api-contract.md).

3. **Profile Analyzer, TF-IDF Similarity & Modular FastAPI Backend (`model/recommendation/analyzer.py`, `ai-service/app/`)**
   - Added `StackSimilarityScorer` (TF-IDF + cosine similarity), `matched_skills`, `missing_skills`, `next_to_learn`, and student readiness scoring.
   - Refactored `ai-service/app/` into `core/`, `db/`, `routes/`, `services/`, and `schemas/` with SQLite persistence (`sqlite3`, 7 relational tables), scrypt + HS256 JWT auth, and `MockERPAdapter`.

4. **Empirical Evaluation for Research Paper**
   - Automated report generator [`scripts/generate_evaluation_report.py`](../scripts/generate_evaluation_report.py) producing [`docs/evaluation-report.md`](evaluation-report.md) directly from live runs (5-fold CV, per-class metrics, confusion matrix, top-15 Gini features, per-stack TreeSHAP drivers, and CPU latency benchmarks).

5. **Sprint 5 Handover Artifacts**
   - Exported OpenAPI schema (`24` paths) to [`docs/openapi.json`](openapi.json) via [`scripts/export_openapi.py`](../scripts/export_openapi.py).
   - Added `GET /api/v1/model/info`, `GET /api/v1/health/details`, global `6 MB` request-size limit middleware, consistent `detail` + `error` JSON envelopes, [`docs/integration-guide-node-gateway.md`](integration-guide-node-gateway.md), and [`docs/run-with-docker.md`](run-with-docker.md).
   - Verified with **142 passing pytest tests** (`tests/test_sprint5_handover.py`, `tests/test_backend_and_ai_integration.py`, `tests/test_resume_extraction_sprint4.py`, etc.) and **55/55 QA checks** (`tests/run_all_qa_tests.py`).

---

## 2. Known Limitations

- **Synthetic Training Corpus:** `student_tech_stack_dataset.csv` ($N=1,000$) is synthetically generated from domain-modeled archetypes. The `1.0000` 5-fold CV accuracy reflects mathematical pipeline consistency and deterministic class separation on synthetic data, **not** empirical accuracy on real-world student cohorts.
- **Rule-Based vs. LLM Extraction:** Default offline `RuleBasedExtractor` relies on regex and taxonomy alias matching; implicit skills, complex prose context, or unmapped synonyms require `LLMExtractor` (which transmits resume text to an external API provider when an API key is configured).
- **Mock ERP Data:** `MockERPAdapter` serves synthetic RTU/SKIT academic records (`is_mock: true`) because live institutional ERP credentials and endpoints are not available.
- **Database Driver:** Persistence uses Python's built-in `sqlite3` repository layer rather than SQLAlchemy/PostgreSQL due to offline sandbox dependency constraints.

---

## 3. Open Items for Sprint 5 (03/01/2027 – 20/02/2027)

1. **Node.js Gateway <-> FastAPI Integration (Lakshya Jain):**
   - Merge `origin/lakshya` into `main` and wire gateway proxy routes to `POST /api/v1/resume/extract`, `POST /api/v1/recommend/from-resume`, `POST /api/v1/recommend?explain=true`, and `GET /api/v1/model/info` using [`docs/integration-guide-node-gateway.md`](integration-guide-node-gateway.md).
2. **React Frontend Live API Integration (Prachi Bhardwaj):**
   - Connect dashboard views, `ResumeUploadDropzone.tsx`, and SHAP waterfall displays to the Node.js gateway instead of `frontend/src/mocks/`.
3. **End-to-End Docker & Real-Cohort Evaluation (Team / Saloni Jain):**
   - Run full `docker compose up --build` integration tests across `mongodb` + `ai-service` + `backend` + `frontend` and collect anonymized real/blinded student profiles for external model validation.
