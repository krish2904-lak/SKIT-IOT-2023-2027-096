# FastAPI Backend, Database & ERP Integration Architecture — Project F-096

**Document:** Backend & ERP Integration Specification (FastAPI + AI/ML Service)  
**Project:** AI Based Tech-Stack Recommendation with ERP Integration (SKIT/DS/2023-2027/CSE-F-096)  
**Author:** Nishant Kumawat (Backend & AI/ML Lead)  
**Date:** December 2026  

---

## 1. Modular Backend Architecture (`ai-service/app/`)

The Python FastAPI service (`ai-service/`) follows a layered separation of concerns while keeping all ML endpoints backward compatible with Lakshya Jain's Node.js Express gateway (`backend/`):

```text
ai-service/
├── requirements.txt
└── app/
    ├── main.py                 # FastAPI app assembly, lifespan warm-up, CORS, global error handler
    ├── schemas.py              # Pydantic v2 request/response models
    ├── core/
    │   ├── config.py           # Env-driven Settings (DATABASE_URL, JWT_SECRET_KEY, ERP_MODE, etc.)
    │   ├── logging.py          # PII-safe structured logging (redacts tokens/passwords, never logs resume text)
    │   └── security.py         # scrypt password hashing + HS256 JWT creation/validation
    ├── db/
    │   ├── database.py         # SQLite relational schema, PRAGMA foreign_keys=ON, transaction manager
    │   └── models.py           # Repository classes (User, Profile, ERP, ResumeMetadata, History)
    ├── services/
    │   ├── auth_service.py     # Registration, login, credential validation
    │   ├── erp_service.py      # ERPConnector interface + MockERPAdapter + course score mapper
    │   ├── profile_service.py  # Profile CRUD, skill/interest normalization, AI profile analysis
    │   ├── recommendation_service.py # RF prediction + TreeSHAP + history recording
    │   └── resume_service.py   # Unified PDF/DOCX/TXT/text extraction & 48-feature mapping
    └── routes/
        ├── system.py           # /health, /api/v1/health/details, /api/v1/model-info, /api/v1/tech-stacks
        ├── auth.py             # /api/v1/auth/{register,login,me}
        ├── profiles.py         # /api/v1/profiles/me{,/skills,/interests,/analysis}
        ├── erp.py              # /api/v1/erp/{students/{id},sync}
        ├── resume.py           # /api/v1/resume/{parse,extract}
        ├── recommendations.py  # /api/v1/recommend{,/explain,/from-resume,/me} + /recommendations/history
        └── explainability.py   # /api/v1/explain{,/global-importance}
```

---

## 2. Relational Database Schema (`ai-service/app/db/database.py`)

Persisted in SQLite (`sqlite3`, configured via `DATABASE_URL`) with foreign keys strictly enforced (`PRAGMA foreign_keys = ON`).

> [!NOTE]
> **Implementation Note on Persistence Driver:** Python's standard library `sqlite3` is used directly with a clean Repository DAO pattern (`ai-service/app/db/models.py`) rather than adding external ORM packages unavailable in offline/sandboxed deployments. The repository interfaces are decoupled from SQLite so SQLAlchemy/PostgreSQL can be swapped in behind the same service contracts if needed.

| Table | Key Columns & Constraints | Relationships |
|---|---|---|
| `users` | `id` (PK), `email` (UNIQUE), `password_hash`, `full_name`, `student_id` (UNIQUE), `role` (`CHECK` in `student`, `admin`) | Parent of `student_profiles`, `recommendation_history` |
| `student_profiles` | `id` (PK), `user_id` (FK UNIQUE), `student_id` (UNIQUE), `semester` (`CHECK 1..8`), `cgpa` (`CHECK 0..10`), `learning_pace` | 1:1 with `users`; parent of skills, interests, ERP & resume metadata |
| `erp_academic_records` | `id` (PK), `profile_id` (FK), `external_student_id`, `cgpa`, `subjects_json`, `course_scores_json`, `is_mock`, `synced_at` | Indexed on `(profile_id, synced_at DESC)` |
| `student_skills` | `id` (PK), `profile_id` (FK), `canonical_name`, `level` (`CHECK`), `source` (`CHECK`) | `UNIQUE(profile_id, canonical_name)` |
| `student_interests` | `id` (PK), `profile_id` (FK), `domain`, `priority` (`CHECK >= 1`), `source` | `UNIQUE(profile_id, domain)` |
| `resume_records` | `id` (PK), `profile_id` (FK), `file_name`, `size_bytes` (`<= 5MB`), `extraction_method`, `extracted_skills_json` | Stores sanitized metadata only; raw resume files/text are **never** stored |
| `recommendation_history` | `id` (PK), `user_id` (FK), `primary_stack_code`, `match_score` (`0..100`), `request_snapshot_json`, `response_payload_json` | Indexed on `(user_id, created_at DESC)` |

---

## 3. Authentication & Security

- **Password Hashing:** `hashlib.scrypt` ($N=16384, r=8, p=1$) with random 16-byte salts verified via `hmac.compare_digest`.
- **JWT Tokens:** Signed `HS256` tokens (`JWT_SECRET_KEY`, `JWT_EXPIRE_MINUTES`) validated by `get_current_user` (strictly required on `/api/v1/profiles/me*`, `/api/v1/erp/sync`, `/api/v1/recommend/me`, `/api/v1/recommendations/history*`, `/api/v1/auth/me`).
- **Gateway Compatibility:** Core ML endpoints (`/api/v1/recommend`, `/api/v1/explain`, `/api/v1/resume/extract`, `/api/v1/resume/parse`, `/api/v1/recommend/from-resume`) accept unauthenticated internal service calls (`get_optional_user`) so Lakshya Jain's Node.js gateway and existing test suites operate seamlessly.

---

## 4. College ERP Integration (`ai-service/app/services/erp_service.py`)

> [!IMPORTANT]
> **Mock ERP Disclaimer:** Live institutional SKIT/RTU ERP APIs and credentials are unavailable in this environment. `MockERPAdapter` implements `ERPConnector` using synthetic academic records (`is_mock: true`, explicit `disclaimer` field) for deterministic development and automated testing. It is **not** a real ERP connection.

- `map_subjects_to_course_scores()` maps institutional course codes/titles (e.g., `6CS4-01 Web Technologies`, `5CS4-02 DBMS`) into the 7 canonical ML academic features (`web_technologies`, `dbms`, `dsa`, `iot_embedded`, `ml_math`, `cloud_computing`, `operating_systems`).
- `POST /api/v1/erp/sync` saves an immutable snapshot in `erp_academic_records` and updates the student profile's authoritative `branch`, `semester`, and `cgpa`.
