# Project Development Notes & Assumptions Log

This document records architectural decisions, working assumptions, and integration points established during each sprint, adhering to the Working Agreement.

---

## Sprint 1

- **Repository Layout & Project Scaffolding:**
  - Placed the React + Tailwind CSS client inside `/frontend` (Vite + TypeScript template) to keep the repository root clean for upcoming backend services (`backend/` for Node.js Express and `ai-service/` for FastAPI).
  - Added a root-level `package.json` proxying `dev`, `build`, and `lint` scripts to `frontend/` so that running `npm run dev` or `npm run build` works identically from either the root or within `/frontend`.

- **Page & Route Naming:**
  - Defined 4 primary student views mapping 1:1 with Prachi's frontend user stories across Sprints 1 to 4:
    1. **Overview Hub (`/overview`):** Shell, welcome banner, academic KPIs, recommendation highlights, and fast navigation.
    2. **Profile & Inputs (`/profile-input`):** Verified ERP academic records, self-declared interests, technical skill self-assessment, and resume upload dropzone placeholder (Sprint 2 preview).
    3. **Recommendations (`/recommendations`):** AI-recommended technology stacks with match scores, difficulty indicators, core tools, and career roles (Sprint 3 preview).
    4. **SHAP Insights (`/explanation`):** Transparent model explainability showing positive/negative feature attributions and prerequisite guidance (Sprint 4 preview).
  - Implemented lightweight client-side state in `App.tsx` (`activeTab`) to enable instantaneous switching and rendering across all 4 screens without external router baggage during the static design phase.

- **Provisional Data Shapes & Mock Isolation:**
  - Isolated all mock payloads into `frontend/src/mocks/` (`student.ts`, `recommendation.ts`, `explanation.ts`) so they can be seamlessly swapped for API gateway calls in Sprint 5.
  - Assumed student profile structure (`StudentProfile`) containing ERP fields (`erpStudentId`, `branch`, `cgpa`, `semester`, `academicYear`) plus user inputs (`interests[]`, `skills[]`, `resumeFileName`).
  - Assumed recommendation payload (`RecommendationItem`) with attributes for `id`, `title`, `category`, `matchScore` (0–100%), `difficulty`, `targetRoles[]`, and `technologies[]`.
  - Assumed SHAP explanation payload (`StackExplanation`) with `baseConfidence`, `summaryText`, `topPositiveFactors[]`, and `topNegativeFactors[]` with `shapValue` weights to anticipate Nishant's Python AI microservice.

- **Empty State Previews:**
  - Provided interactive state preview toggles on the Profile, Recommendations, and Explanation screens ("State Preview: Form/Card Layout vs. Empty State") so reviewers can inspect both empty and populated low-fidelity states directly in the browser.

- **Design System & Styling:**
  - Standardized on Tailwind CSS with a clean, academic-focused palette (Slate neutrals with Blue, Emerald, Indigo, and Rose accents).
  - Designed responsive mobile-friendly sidebar and header with persistent ERP connectivity and branch indicators (`CSE (IoT) • F-096`).

---

## Sprint 2 — Student Input Interface & Data Collection Engine

- **Modular Input Components (`frontend/src/components/inputs/`):**
  - **`DomainInterestPicker`:** Rich interactive domain catalog aligned with the ML model's 7 standardized interest domains (`web_development`, `ai_ml`, `cloud_devops`, `iot_embedded`, `data_analytics`, `cybersecurity`, `mobile_dev`). Includes category filters, fast search, CSE-IoT presets, and primary/secondary domain tracking.
  - **`SkillInputCollector`:** Standardized 35+ technical skill taxonomy mapped directly to `model/preprocessing/features.py`. Includes intelligent search autocomplete, domain-contextual quick-add recommendations, 3-tier proficiency rating (Beginner, Intermediate, Advanced), and data source provenance tagging (`ERP_COURSEWORK`, `RESUME_PARSED`, `SELF_REPORTED`).
  - **`AcademicProjectMilestones`:** Quantifiable project and certification milestone collectors matching FastAPI `StudentProfileRequest` (`projects_completed`, `certifications_count`), along with live synchronization and alignment to the 7 core ERP academic course marks.
  - **`WorkloadCommitmentCollector`:** Captures student target career role with quick suggestions, weekly dedicated hours slider (5–40 hrs/wk) with dynamic workload feedback, and 3 learning pace strategies (`Self-Paced`, `Balanced`, `Intensive`).
  - **`ResumeUploadDropzone`:** Drag-and-drop resume ingestion supporting PDF, DOCX, and TXT with animated parsing progress, text entity extraction, and instant integration into the active skills inventory.
  - **`ProfileReadinessCard`:** Live 0–100% data collection health meter evaluating vector readiness across the 5 required input categories with demo profile population and ERP baseline reset actions.

- **Unified Orchestration & State Flow (`InputFormPage.tsx` & `ProfileInputView.tsx`):**
  - Modularized `InputFormPage` to seamlessly orchestrate the 6 input components with section anchor filters, sticky action footer with real-time vector summaries, and robust client-side validation.
  - Synchronized `DashboardContext` and types (`StudentInputFormData`, `StudentProfile`, `AcademicScoresData`) for full alignment with the backend and AI microservice schemas.

---

## Sprint 3 — Recommendation Technology Stack Display Screens

- **Full 7-Stack Catalog & Stack-Specific SHAP Mock Alignment (`frontend/src/mocks/`):**
  - Expanded `recommendation.ts` to cover all 7 ML catalog stacks (`MERN_FULL_STACK`, `IOT_EMBEDDED_SYSTEMS`, `AI_ML_ENGINEERING`, `CLOUD_DEVOPS`, `DATA_ANALYTICS`, `MOBILE_APP_DEV`, `CYBERSECURITY`) with component layer descriptions and 3-phase roadmaps aligned to `model/recommendation/tech_stacks.py`.
  - Updated `explanation.ts` and `mockApi.ts` with `getExplanationForStack()` so selecting any stack dynamically renders stack-relevant positive/negative SHAP drivers.
- **Modular Recommendation UI Components (`frontend/src/components/recommendation/`):**
  - **`RecommendationSummaryHero`:** Highlights the #1 primary recommended stack with match score, prep horizon, and live overlap percentage against the student's existing skills.
  - **`RecommendationFilterBar`:** Live search (by stack title, tool, or role), domain category filters, difficulty filter, sort selector (`MATCH`, `RANK`, `PREP`), and `Split Inspector` / `Catalog Grid` layout toggle.
  - **`RecommendationCard`:** Ranked recommendation card with visual compatibility progress bar, skill coverage ratio, preview tech badges, and history bookmarking.
  - **`TechStackLayerBreakdown`:** Groups recommended technologies by architectural layer (`Frontend`, `Backend`, `Database`, `DevOps`, `AI_ML`, `IoT`), showing tool descriptions and live student profile skill match vs. learning gaps.
  - **`LearningRoadmapTimeline`:** Interactive 3-phase execution timeline with milestone completion toggles, recommended resources, and copy-to-clipboard support.
- **Inline Inspector Fix (`DashboardContext.tsx` & `RecommendationsPage.tsx`):**
  - Added `handleInspectStack` so clicking a stack card updates the inline detail inspector and SHAP waterfall chart on the Recommendations screen without forcing an immediate tab switch, while preserving explicit navigation to the full SHAP report screen.


