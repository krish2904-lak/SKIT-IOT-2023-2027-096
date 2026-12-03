# F-096 Backend

The Express API owns profile data, resume metadata, and persisted recommendation runs. It validates externally issued HS256 bearer tokens, scopes student records to the token subject, and proxies recommendation and resume-parsing requests to the FastAPI model service. The browser never calls FastAPI directly.

## Runtime requirements

- Node.js 20.19 or later
- MongoDB
- Python dependencies from `ai-service/requirements.txt` and a working model setup
- An external identity provider that issues compatible HS256 access tokens

There is no registration, login, or token-issuance endpoint. Configure `JWT_SECRET` to the same secret used by the trusted issuer. It must contain at least 32 UTF-8 bytes. The API accepts tokens with a non-empty `sub`, integer `iat` and `exp`, valid HS256 signature, and an age no greater than 15 minutes. Set `JWT_ISSUER` and `JWT_AUDIENCE` when those values are defined by the identity-provider contract; configured claims are enforced.

## Local setup

1. Copy `.env.example` to `.env`. Set `MONGODB_URI` and a randomly generated `JWT_SECRET`. Set exact frontend origins in `CORS_ORIGINS`; in production both a strong secret and explicit origins are required. Do not commit `.env` or share its secret.
2. Start the model service from `ai-service/`:

   ```powershell
   python -m pip install -r requirements.txt
   python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

3. Start Express from `backend/`:

   ```powershell
   npm ci
   npm run dev
   ```

4. Start the frontend from `frontend/` with `npm ci` and `npm run dev`. The Vite development server proxies `/api` to `http://127.0.0.1:5000`; `VITE_API_BASE_URL` can override the frontend API base URL.

`GET /api/health` reports MongoDB connectivity; `/api/health/live` is the process liveness probe and `/api/health/ready` requires MongoDB and model-service readiness. The API needs a trusted ERP snapshot before recommendations can be generated. No institutional ERP connector is configured, so `POST /api/profile/erp` returns `503 SERVICE_UNAVAILABLE`. For local-only synthetic testing, `npm run seed` creates a clearly synthetic profile and ERP record while `NODE_ENV=development`; it does not create an account or issue a token.

When approved model artifacts are absent, FastAPI remains available for resume parsing but reports `503` readiness and recommendation/model-info/SHAP responses without triggering training. From the repository root, see [the operations guide](../docs/backend-operations.md) for the isolated Compose setup, environment variables, backup, restore, and deployment limitations:

```bash
cp deploy/.env.example deploy/.env
# Replace all secret placeholders with distinct generated values.
docker compose --env-file deploy/.env config --quiet
docker compose --env-file deploy/.env up --build -d
```

## API behavior

All success responses use `{ "success": true, "data": ... }`; errors use `{ "success": false, "error": { "code", "message", "details", "requestId" } }`.

| Route | Behavior |
|---|---|
| `GET /api/health` | Public MongoDB connectivity check (backward-compatible probe). |
| `GET /api/health/live` | Public process liveness probe; no dependency checks. |
| `GET /api/health/ready` | Public readiness probe; requires MongoDB and FastAPI model readiness. |
| `GET /api/profile` | Returns the authenticated user's profile, linked trusted ERP snapshot, and latest parsed-resume metadata. |
| `PUT /api/profile` | Creates or updates editable profile fields. Browser-submitted skills are always self-reported and unverified; existing ERP/resume-sourced skills are preserved. |
| `POST /api/profile/erp` | Returns `503` until a trusted ERP connector is configured. |
| `POST /api/profile/resume` | Parses one PDF or DOCX up to 5 MiB and returns `201`. The file is held in memory and is not retained. The gateway forwards a manual profile assembled from the authenticated profile and linked trusted ERP snapshot. Parsed metadata and skill names are persisted; the 48-value `mappedFeatures` result is returned for the upload response only. |
| `GET /api/recommendations` | Lists the authenticated user's stored candidates; supports `page`, `limit` (1–100), and exact `category`. |
| `POST /api/recommendations` | Calls FastAPI using canonical profile/ERP/resume data and stores the returned candidates. A trusted ERP snapshot is required. |
| `GET /api/recommendations/:id` | Returns an owned recommendation. |
| `GET /api/recommendations/:id/explanation` | Returns the stored model explanation. |
| `GET /api/recommendations/:id/roadmap` | Returns the stored roadmap. |
| `GET /api/history` | Lists one latest-ranked summary per generated run; history is automatic and has no separate save operation. |

Resume uploads accept only PDF and DOCX and reject empty or oversized content. The gateway sends the `file` and generated `manual_profile` multipart fields to FastAPI. It validates extraction fields, the merged profile, and exactly 48 finite normalized feature values before persisting metadata. Original file bytes and feature maps are not stored. Recommendation inputs keep manual skills/domains first, append resume-only values, and prefer positive manually entered project/certification counts over extracted counts.

The API uses in-memory per-IP limits: 120 requests per 15 minutes globally and 10 resume uploads per 15 minutes by default. Override with `API_RATE_LIMIT_WINDOW_MS`, `API_RATE_LIMIT_MAX`, and `RESUME_RATE_LIMIT_MAX`. The built-in memory store is per process; multi-replica deployments need a shared rate-limit store or an equivalent gateway policy. If deployed behind trusted proxies, set `TRUST_PROXY_HOPS` to the exact trusted hop count; do not enable broad proxy trust.

Express logs method, status, and response time only; it does not log request paths, query strings, IP addresses, headers, bodies, or resume data.

Recommendation model scores are returned on a `0_TO_100` scale but are marked `UNCALIBRATED`; they are not probabilities, confidence, or outcome guarantees. The separate `confidence.value` remains `null`. SHAP contributions are model attributions on the model's probability output scale, not score boosts. Missing matched ERP subject scores are omitted by the adapter, then currently receive FastAPI's schema default of `70.0`; disclose this model-side default rather than presenting it as an ERP fact. The adapter supplies the actual ERP CGPA and other canonical values.

## Tests

From `backend/`, run:

```powershell
npm test
```
