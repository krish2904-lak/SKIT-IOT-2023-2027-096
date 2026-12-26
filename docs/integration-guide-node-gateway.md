# Node.js Gateway <-> FastAPI AI Service Integration Guide (Sprint 5)

**Target Audience:** Lakshya Jain (Node.js API Gateway Lead)  
**Author:** Nishant Kumawat (AI/ML Core Lead)  
**OpenAPI Spec:** [`docs/openapi.json`](openapi.json)  

> **Regenerating `docs/openapi.json`:** Whenever FastAPI routes or Pydantic schemas change, run from the repository root:
> ```bash
> python scripts/export_openapi.py
> ```

---

## 1. Base URLs & Service Discovery

| Environment | Base URL | Notes |
|---|---|---|
| Local Development | `http://127.0.0.1:8000` | Start via `uvicorn --app-dir ai-service app.main:app --host 0.0.0.0 --port 8000` |
| Docker Compose Network | `http://ai-service:8000` | Internal service name defined in `docker-compose.yml` |
| Gateway Config Env Var | `AI_SERVICE_URL` | Defaults to `http://127.0.0.1:8000` (local) / `http://ai-service:8000` (Docker) |

---

## 2. Core Gateway Endpoints

| Method | Path | Purpose | Typical Latency |
|---|---|---|---|
| `GET` | `/health` | Liveness check (`{"status":"ok","service":"ai-service"}`) | `< 5 ms` |
| `GET` | `/api/v1/health/details` | Extended readiness (SQLite DB + ERP adapter mode) | `< 10 ms` |
| `GET` | `/api/v1/model/info` | Model version, `feature_count` (48), `stack_list` (7 stacks), metrics | `< 10 ms` |
| `GET` | `/api/v1/model-info` | Legacy alias for model metadata (backward compatible) | `< 10 ms` |
| `GET` | `/api/v1/tech-stacks` | Full catalog of 7 stacks, technologies, and 3-phase roadmaps | `< 10 ms` |
| `POST` | `/api/v1/recommend?explain=true` | Top-K stack ranking, matched/missing skills, TF-IDF similarity, optional SHAP | `20–40 ms` |
| `POST` | `/api/v1/explain` | Detailed `StackExplanation` (`topPositiveFactors`, `topNegativeFactors`, remedies) | `15–30 ms` |
| `POST` | `/api/v1/resume/extract` | Extract skills/domains/CGPA from `.pdf`/`.docx`/`.txt` or pasted text + confidences | `30–150 ms` (offline) |
| `POST` | `/api/v1/recommend/from-resume?explain=true` | End-to-end resume extraction + manual merge + recommendation + SHAP | `50–200 ms` (offline) |
| `POST` | `/api/v1/resume/parse` | Legacy PDF/DOCX-only parser (preserved for backward compatibility) | `30–150 ms` |

---

## 3. Recommended Gateway Timeouts

Use `AbortController` on every Node.js `fetch` call to prevent hung gateway workers:
- **Health / Model Info (`GET`):** `3,000 ms`
- **Recommend / Explain (`POST` JSON):** `15,000 ms`
- **Resume Extract / Recommend-from-Resume (`POST` multipart/LLM):** `30,000 ms` (covers optional external LLM timeout + rule-based fallback)

---

## 4. Error Envelope & HTTP Status Codes

Every 4xx/5xx response preserves FastAPI's `detail` field alongside a consistent `error` object:

```json
{
  "detail": "Unsupported file format '.exe'. Only .pdf, .docx, and .txt files are accepted.",
  "error": {
    "code": "UNSUPPORTED_MEDIA_TYPE",
    "message": "Unsupported file format '.exe'. Only .pdf, .docx, and .txt files are accepted.",
    "status": 415
  }
}
```

| HTTP Status | `error.code` | Cause & Gateway Action |
|---|---|---|
| `400` | `BAD_REQUEST` | Invalid legacy parse request or malformed `Content-Length`; map to 400/422. |
| `413` | `FILE_TOO_LARGE` | Resume exceeds `5 MB` or raw body exceeds `6 MB`; reject upload to user with 413. |
| `415` | `UNSUPPORTED_MEDIA_TYPE` | Extension is not `.pdf`, `.docx`, or `.txt`; reject upload with 415. |
| `422` | `VALIDATION_ERROR` | Empty/corrupt/image-only PDF or invalid JSON schema; surface validation error. |
| `500` | `INTERNAL_ERROR` | Unexpected AI/SHAP failure (stack traces never exposed). |
| `503` | `SERVICE_UNAVAILABLE` | Model artifact unavailable; gateway should degrade gracefully or retry. |

---

## 5. Request Examples (`curl` & Node.js `fetch`)

### 5.1 Health & Model Readiness Check

```bash
curl -s http://127.0.0.1:8000/api/v1/model/info
```

```javascript
const controller = new AbortController();
const timer = setTimeout(() => controller.abort(), 3000);
try {
  const res = await fetch(`${process.env.AI_SERVICE_URL || 'http://127.0.0.1:8000'}/api/v1/model/info`, {
    signal: controller.signal,
  });
  if (!res.ok) throw new Error(`AI model info failed: ${res.status}`);
  const modelInfo = await res.json();
  // modelInfo: { status: "ready", model_version, feature_count: 48, stack_list: [...] }
} finally {
  clearTimeout(timer);
}
```

### 5.2 Recommendation + TreeSHAP Explanation

```bash
curl -s -X POST "http://127.0.0.1:8000/api/v1/recommend?explain=true" \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": "STU-2023-096",
    "cgpa": 8.6,
    "academic_scores": { "web_technologies": 91, "dbms": 84, "dsa": 88 },
    "interests": ["web_development"],
    "skills": [{ "name": "react", "level": "advanced", "source": "SELF_REPORTED" }],
    "projects_completed": 3,
    "certifications_count": 1,
    "top_k": 3
  }'
```

```javascript
async function fetchRecommendations(payload, aiBaseUrl = 'http://127.0.0.1:8000') {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 15000);
  try {
    const res = await fetch(`${aiBaseUrl}/api/v1/recommend?explain=true`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(payload),
      signal: controller.signal,
    });
    const body = await res.json();
    if (!res.ok) {
      const err = new Error(body?.error?.message || 'Recommendation request failed');
      err.statusCode = res.status;
      err.code = body?.error?.code || 'UPSTREAM_SERVICE_ERROR';
      throw err;
    }
    return body;
  } finally {
    clearTimeout(timeout);
  }
}
```

---

## 6. Resume Upload & Extraction Flow (Gateway -> AI Service)

1. **Client -> Node Gateway:** Frontend uploads `multipart/form-data` (`file` in `.pdf`, `.docx`, or `.txt`, max **5 MB**) via `multer({ storage: multer.memoryStorage(), limits: { fileSize: 5 * 1024 * 1024 } })`. Never write uploaded resumes to disk.
2. **Gateway -> FastAPI (`POST /api/v1/resume/extract`):** Forward the buffer in memory along with optional `manual_profile` JSON (student form inputs + synced ERP scores).
   - **Precedence Rule ("Manual Wins"):** Any field present in `manual_profile` overrides resume-extracted attributes; resume values only fill missing fields, and remaining gaps fall back to training pipeline defaults.
3. **Gateway Persistence:** Persist only `extracted_skills`, `extracted_domains`, `projects_count`, `certifications_count`, and `confidences` in MongoDB — **never** store raw resume bytes or plain-text PII.

```javascript
async function extractResumeInMemory(multerFile, manualProfile = null, aiBaseUrl = 'http://127.0.0.1:8000') {
  const form = new FormData();
  form.append(
    'file',
    new Blob([multerFile.buffer], { type: multerFile.mimetype }),
    multerFile.originalname.replace(/[\r\n]/g, '').slice(0, 180)
  );
  if (manualProfile) {
    form.append('manual_profile', JSON.stringify(manualProfile));
  }

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 30000);
  try {
    const res = await fetch(`${aiBaseUrl}/api/v1/resume/extract`, {
      method: 'POST',
      body: form,
      signal: controller.signal,
    });
    const body = await res.json();
    if (!res.ok) {
      const err = new Error(body?.error?.message || 'Resume extraction failed');
      err.statusCode = res.status;
      err.code = body?.error?.code || 'UPSTREAM_SERVICE_ERROR';
      throw err;
    }
    return body; // { extraction_method, extracted_skills, mapped_features, confidences, merged_profile }
  } finally {
    clearTimeout(timeout);
  }
}
```
