# Sprint 4 Progress & Handoff Log — Backend + AI/ML Core (Nishant Kumawat)

**Project:** F-096 "AI Based Tech-Stack Recommendation with ERP Integration"  
**Branch:** `nishant`  
**Role:** Nishant Kumawat (Backend & AI/ML Core Lead)  
**Date:** 16 December 2026 (Sprint 4: 01/11/26 – 02/01/27)  

---

## 1. Executive Summary

Both the **FastAPI Backend Architecture** (`ai-service/`) and the **AI/ML Core Engine** (`model/`) have been audited, synchronized with `origin/main` QA & deployment updates, prepared for **Sprint 5 Node.js Gateway Handover**, documented, and verified end-to-end.

- **Pytest Suite:** **142 passed, 0 failed** (`pytest -v`).
- **QA Suite (`tests/run_all_qa_tests.py`):** **55/55 passed** (100% pass rate).
- **Deployment Smoke Verifier (`scripts/verify_deployment.py --mode=inprocess`):** Passed.
- **5-Fold Cross-Validation (`model.training.evaluate --cv`):** Mean Accuracy `1.0000 (+/- 0.0000)`, Mean Macro F1 `1.0000 (+/- 0.0000)` on the synthetic dataset.

### Sprint 5 Handover Prep (16 December 2026)
- Exported FastAPI OpenAPI schema (`24 paths`) to `docs/openapi.json` via `scripts/export_openapi.py`.
- Added gateway-facing `GET /api/v1/model/info` returning `model_version`, `feature_count` (48), and `stack_list` (7 stacks).
- Verified CORS configuration, added global 6 MB HTTP request-size limit middleware returning 413 (`FILE_TOO_LARGE`), and standardized error responses (`detail` preserved + structured `error: {code, message, status}`).
- Added `docs/integration-guide-node-gateway.md`, `docs/run-with-docker.md`, and `tests/test_sprint5_handover.py` (5 passing tests).

---

## 2. December 2026 Additions & Bug Fixes

### A. Modular FastAPI Backend (`ai-service/app/`)
- Refactored monolithic `main.py` into clean separation of concerns:
  - `core/`: `config.py` (env config), `logging.py` (PII-safe log formatter), `security.py` (`hashlib.scrypt` password hashing + HS256 JWT Bearer auth).
  - `db/`: `database.py` & `models.py` — SQLite relational persistence (`users`, `student_profiles`, `erp_academic_records`, `student_skills`, `student_interests`, `resume_records`, `recommendation_history`) with `PRAGMA foreign_keys = ON`, unique/check constraints, and indexes.
  - `services/`: `auth_service.py`, `profile_service.py`, `erp_service.py`, `resume_service.py`, `recommendation_service.py`.
  - `routes/`: `system.py`, `auth.py`, `profiles.py`, `erp.py`, `resume.py`, `recommendations.py`, `explainability.py`.
- Implemented **Mock ERP Adapter** (`MockERPAdapter` implementing `ERPConnector`) with course-to-feature mapping and explicit `is_mock: true` disclosure.
- Updated `ai-service/requirements.txt` and `.env.example`.

### B. AI/ML Fixes & Enhancements (`model/`)
- **`.txt` Upload Fix:** Wired `/api/v1/resume/extract` and `/api/v1/recommend/from-resume` to `model.resume.parser.extract_text_from_file` so `.txt` files are accepted alongside `.pdf` and `.docx` (while keeping legacy `/api/v1/resume/parse` 100% backward compatible).
- **Skill Weight & `resume_features` Fix:** Added `"expert": 3.0` and `"unknown": 1.5` to `SKILL_LEVEL_WEIGHTS` and implemented `resume_features` blending in `StudentDataPreprocessor.transform_single`.
- **LLM Extractor Gemini Fix:** Auto-selects Gemini's OpenAI-compatible endpoint when `GEMINI_API_KEY` is provided without explicit `LLM_BASE_URL`, and fixed bullet mojibake in `RuleBasedExtractor`.
- **Profile Analyzer & TF-IDF Cosine Similarity (`model/recommendation/analyzer.py`):** Added `StackSimilarityScorer`, `analyze_stack_fit()` (`matched_skills`, `missing_skills`, `next_to_learn`), and `analyze_student_profile()`, plus `learning_prerequisites` and `explanation_note` in `ShapExplainer.explain_vector()`.

---

## 3. Blocker / Environment Note

- **SQLAlchemy / External PyPI Installs:** Network access to PyPI is restricted in this environment, so `sqlalchemy` is not installed in `.venv`. Relational persistence is implemented using Python 3.12's built-in `sqlite3` (`3.49.1`) behind clean repository classes (`ai-service/app/db/models.py`), requiring zero extra packages.
- **Live Institutional ERP:** Real SKIT/RTU ERP API credentials are unavailable; `MockERPAdapter` supplies synthetic records clearly marked `is_mock: true`.

---

## 4. Team Dependencies

- **Lakshya Jain (`backend/` Node.js Gateway):** Merge `origin/lakshya` when ready; `ai-service` preserves all gateway endpoints and now also populates `explanation.learning_prerequisites` and `explanation.top_features[].explanation_note` expected by `recommendation.service.js`.
- **Prachi Bhardwaj (`frontend/`):** React UI integration with live gateway/API endpoints remains in Prachi's scope.
