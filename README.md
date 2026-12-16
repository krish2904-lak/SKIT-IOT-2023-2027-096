# 🚀 F-096 — AI Based Tech-Stack Recommendation with ERP Integration

<p align="center">

## 🎓 AI-Powered Technology Stack Recommendation System

### Personalized • Intelligent • Explainable • ERP Integrated

</p>

---

## 📌 Project Information

| Field | Details |
|---|---|
| **Project ID** | F-096 |
| **Project Title** | AI Based Tech-Stack Recommendation with ERP Integration |
| **Branch** | CSE (IOT) |
| **Section** | A-02 |
| **Project Track** | R&D / Innovation |
| **SDG** | SDG 4 — Quality Education |
| **External Evaluation** | Research Paper Publication |

---
# 👥 Team Members

| S. No. | Team Member |
|---|---|
| 1 | Nishant Kumawat |
| 2 | Lakshya Jain |
| 3 | Prachi Bhardwaj |
| 4 | Saloni Jain |

# 🧠 About The Project

Choosing the right technology stack is one of the most important
decisions while developing a software project.

Students often face difficulty in selecting an appropriate technology
stack according to their project requirements, technical skills,
experience, and academic background.

The **AI Based Tech-Stack Recommendation with ERP Integration**
project aims to develop an intelligent recommendation system that
analyzes project requirements, student inputs, resume information,
skills, and academic-related information to recommend suitable
technology stacks.

The proposed system combines **AI/ML-based recommendation,
resume analysis, skill extraction, explainability, and ERP
integration** to provide personalized technology recommendations.

---

# 🎯 Problem Statement

Students often lack personalized guidance when choosing a suitable
technology stack for their projects.

This project analyzes:

- Project requirements
- Student inputs
- Student skills
- Resume information
- Academic performance
- Relevant ERP information

The system uses these inputs to recommend suitable technologies
based on individual skills, project requirements, and academic
performance.

---

# 💡 Proposed Solution

The proposed system provides an intelligent platform where students
can enter information about their project and technical background.

The system processes the provided information and generates a
personalized technology-stack recommendation.

### High-Level Workflow

```text
                    👨‍🎓 Student
                        │
                        ▼
              ┌───────────────────┐
              │ Project & Student │
              │     Inputs        │
              └─────────┬─────────┘
                        │
                        ▼
              ┌───────────────────┐
              │ Data Processing & │
              │ Feature Extraction│
              └─────────┬─────────┘
                        │
              ┌─────────┴─────────┐
              ▼                   ▼
       📄 Resume Analysis     🎓 ERP / Academic
              │                   Information
              └─────────┬─────────┘
                        ▼
              ┌───────────────────┐
              │ AI / ML           │
              │ Recommendation    │
              │ Model             │
              └─────────┬─────────┘
                        │
                        ▼
              ┌───────────────────┐
              │ Technology Stack  │
              │ Scoring & Ranking │
              └─────────┬─────────┘
                        │
                        ▼
              ┌───────────────────┐
              │ Recommended Stack │
              │ + Explanation     │
              └─────────┬─────────┘
                        │
                        ▼
                📊 React Dashboard
```

---

## 🏆 Sprint Status & Deliverables (Track: Nishant Kumawat)

| Sprint | Focus Area | Dates | Deliverables / Status |
|---|---|---|---|
| **Sprint 1** | Requirement Analysis & Architecture | 10/08/26 – 22/08/26 | ✅ **Completed**: System Architecture (`docs/system-architecture.md`), SRS Specification (`docs/srs-requirements.md`), ERP & Microservice Contracts. |
| **Sprint 2** | Data Collection & Preparation | 23/08/26 – 30/09/26 | ✅ **Completed**: 48-feature extraction pipeline (`model/preprocessing/`), 1,000-record dataset (`model/data/student_tech_stack_dataset.csv`), Data Dictionary (`docs/dataset-and-features.md`), Isolated Test Fixtures (`model/data/sample_student_profiles.json`). |
| **Sprint 3** | Tech Stack Prediction Model | 01/10/26 – 31/10/26 | ✅ **Completed**: Random Forest recommendation model (`model/training/train.py`), Top-K ranking engine (`model/recommendation/predictor.py`), FastAPI service (`ai-service/app/main.py`), automated test suite (`tests/`), Technical Docs (`docs/model-documentation.md`). |
| **Sprint 4** | Resume Parsing & Explainability | 01/11/26 – 02/01/27 | 🔄 **In Progress (Backend + AI/ML Core & Sprint 5 Handover Ready)**:<br>• ✅ **TreeSHAP Explainability**: Singleton `ShapExplainer` (`model/explainability/shap_explainer.py`), additive feature attributions, plain-English summary generator, human-readable labels (`labels.py`), global SHAP importance API (`/api/v1/explain/global-importance`).<br>• ✅ **Resume Extraction Pipeline**: `model/resume/` with `skills_taxonomy.json` mapping 31 skills and 7 domains; dual extractors (`RuleBasedExtractor` default offline deterministic & `LLMExtractor` with automatic fallback); in-memory ingestion of `.pdf`, `.docx`, `.txt`, and pasted text with strict 5MB limit and zero disk persistence.<br>• ✅ **Profile Analyzer & TF-IDF Similarity**: `model/recommendation/analyzer.py` providing TF-IDF cosine similarity scoring, matched/missing skill breakdowns, next-to-learn steps, and student profile readiness diagnostics.<br>• ✅ **Modular FastAPI Backend (`ai-service/app/`)**: Clean separation across `core/`, `db/`, `routes/`, `services/`, and `schemas/` with SQLite relational persistence (7 normalized tables with foreign keys), HS256 JWT + scrypt authentication, `MockERPAdapter` academic synchronization, global 6 MB request-size guard, consistent `detail` + `error` JSON envelopes, and `/api/v1/model/info`.<br>• ✅ **Sprint 5 Handover Prep**: Exported OpenAPI spec (`docs/openapi.json` via `scripts/export_openapi.py`), gateway integration guide (`docs/integration-guide-node-gateway.md`), and Docker run guide (`docs/run-with-docker.md`).<br>• ✅ **Evaluation for Research Paper**: `scripts/generate_evaluation_report.py` executing 5-fold CV, confusion matrix, top 15 Gini features, SHAP per-stack drivers, latency profiles -> `docs/evaluation-report.md`.<br>• ✅ **Test Suite**: **142** automated unit, integration, and QA tests passing (`pytest -v`) plus **55/55** QA checks via `tests/run_all_qa_tests.py`.<br>• ⏳ **Remaining in Sprint 4**: Node.js Gateway (`origin/lakshya` merge) & React frontend live integration (Lakshya / Prachi). |
| **Sprint 5** | Backend API System Integration | 03/01/27 – 20/02/27 | ⏳ *Planned Future Work*: Node.js gateway integration with FastAPI. |
| **Sprint 6** | System Testing & Deployment | 21/02/27 – 15/03/27 | ⏳ *Planned Future Work*: End-to-end integration testing and deployment. |

---

## 🛠️ AI / ML Architecture & Technology Stacks

The model maps student inputs across 48 normalized features to **7 core target technology stacks**:
1. `MERN_FULL_STACK`: Modern Full-Stack Web & Cloud (React, Node.js, Express, MongoDB, Tailwind)
2. `AI_ML_ENGINEERING`: Applied AI & Intelligent Web Services (Python, FastAPI, scikit-learn, PyTorch, Pandas)
3. `IOT_EMBEDDED_SYSTEMS`: IoT Cloud Gateway & Smart Edge Systems (ESP32, C/C++, MQTT, InfluxDB, React)
4. `CLOUD_DEVOPS`: Cloud Native Infrastructure & DevOps (Docker, Kubernetes, Linux, AWS, CI/CD)
5. `MOBILE_APP_DEV`: Cross-Platform Mobile Applications (Flutter, Dart, Firebase, SQLite)
6. `DATA_ANALYTICS`: Data Engineering & Business Analytics (Python, SQL, PostgreSQL, PowerBI/Tableau)
7. `CYBERSECURITY`: Security Engineering & Network Defense (Linux, Python, Wireshark, Cryptography)

---

## 🚀 Quickstart Guide

### 1. Environment Setup
```bash
# Clone the repository and switch to nishant branch
git clone https://github.com/krish2904-lak/SKIT-IOT-2023-2027-096.git
cd SKIT-IOT-2023-2027-096
git checkout nishant

# Create and activate virtual environment (Python 3.10+)
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# Install dependencies (runtime + testing)
pip install -r requirements-dev.txt
# Or for production runtime only:
# pip install -r requirements.txt
```

### 2. Generate Dataset & Train Model
```bash
# Generate the 1,000-record student training dataset
python -m model.data.dataset_generator

# Train the Random Forest Classifier
python -m model.training.train --n-estimators 100 --max-depth 15

# Evaluate with 5-fold cross validation
python -m model.training.evaluate --cv

# Generate research paper evaluation report (5-fold CV, confusion matrix, SHAP, latency)
python scripts/generate_evaluation_report.py
```

### 3. Run Automated Tests
```bash
pytest -v
```
*Current test suite: **142 passing tests** across backend auth, SQLite persistence, ERP integration, preprocessing, prediction, TF-IDF similarity, evaluation, API schemas, TreeSHAP explainability, Sprint 5 gateway handover contracts, deployment/smoke QA invariants, and resume extraction.*

### 4. Environment Configuration & Running the FastAPI Backend / AI Service
```bash
# Copy environment template and configure optional secrets (never commit .env)
cp .env.example .env

# Export/refresh OpenAPI specification (docs/openapi.json)
python scripts/export_openapi.py

# Start FastAPI service (run from repository root)
uvicorn --app-dir ai-service app.main:app --host 0.0.0.0 --port 8000 --reload
```
- Interactive Swagger API Docs: `http://localhost:8000/docs`
- Exported OpenAPI Spec: [`docs/openapi.json`](docs/openapi.json) (regenerate via `python scripts/export_openapi.py`)
- Health Check (baseline service status): `GET http://localhost:8000/health`
- Detailed Health Check (includes SQLite & ERP status): `GET http://localhost:8000/api/v1/health/details`
- Gateway Model Info (`model_version`, `feature_count`, `stack_list`): `GET http://localhost:8000/api/v1/model/info` (legacy alias: `/api/v1/model-info`)
- Technology Stack Catalog: `GET http://localhost:8000/api/v1/tech-stacks`
- Authentication: `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me`
- Student Profile & Analysis: `GET/PUT /api/v1/profiles/me`, `PUT /api/v1/profiles/me/skills`, `PUT /api/v1/profiles/me/interests`, `GET /api/v1/profiles/me/analysis`
- Mock ERP Integration: `GET /api/v1/erp/students/{student_id}`, `POST /api/v1/erp/sync` *(Mock synthetic adapter; not connected to live college ERP)*
- Recommendation Endpoints:
  - Standard / Explainable: `POST /api/v1/recommend` (`?explain=true`) & `POST /api/v1/recommend/explain`
  - Authenticated Profile + History: `POST /api/v1/recommend/me`
  - History CRUD: `GET /api/v1/recommendations/history`, `GET/DELETE /api/v1/recommendations/history/{record_id}`
  - End-to-End from Resume: `POST /api/v1/recommend/from-resume`
- Explainability Endpoints: `POST /api/v1/explain`, `GET /api/v1/explain/global-importance`
- Resume Extraction Endpoints: `POST /api/v1/resume/extract`, `POST /api/v1/resume/parse` (legacy PDF/DOCX)
- Node.js Gateway Integration Guide (Sprint 5): [`docs/integration-guide-node-gateway.md`](docs/integration-guide-node-gateway.md)
- Docker Standalone Guide: [`docs/run-with-docker.md`](docs/run-with-docker.md)
- Backend & ERP Architecture Documentation: [`docs/backend-and-erp-architecture.md`](docs/backend-and-erp-architecture.md)
- Explainability API Contract: [`docs/explainability-api-contract.md`](docs/explainability-api-contract.md)
- Resume Extraction API Contract: [`docs/resume-extraction-api-contract.md`](docs/resume-extraction-api-contract.md)
- Evaluation & Benchmark Report: [`docs/evaluation-report.md`](docs/evaluation-report.md)
