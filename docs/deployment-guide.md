# Deployment & CI/CD Verification Guide

**Author & Deployment Lead:** Saloni Jain (Data, Testing & Deployment)  
**Project ID:** SKIT/DS/2023-2027/CSE-F-096  
**Last Updated:** December 4, 2026  

---

## 1. Service Topology

The F-096 platform is packaged as four containerized services orchestrated via `docker-compose.yml`:

| Service | Runtime | Container Port | Host Port (Default) | Health Endpoint |
|---|---|---|---|---|
| `mongodb` | `mongo:7` | `27017` | `27017` | `mongosh` `ping` |
| `ai-service` | Python 3.12 + FastAPI + Uvicorn | `8000` | `8000` | `GET /health` |
| `backend` | Node.js 22 + Express | `5000` | `5000` | `GET /api/health` |
| `frontend` | Nginx 1.27 + React/Vite Static Build | `80` | `3000` | `GET /nginx-health` |

---

## 2. Environment Configuration

Copy `.env.example` to `.env` at the repository root before launching containers:

```bash
cp .env.example .env
```

Key environment variables:
- `PORT`, `NODE_ENV`, `MONGODB_URI`, `AI_SERVICE_URL` — Node.js Express gateway settings.
- `AI_SERVICE_PORT`, `AI_SERVICE_HOST`, `AI_SERVICE_ENV` — FastAPI AI microservice settings.
- `LLM_API_KEY`, `LLM_MODEL_NAME`, `LLM_BASE_URL` — Optional LLM resume extractor configuration (falls back cleanly to `RuleBasedExtractor` when `LLM_API_KEY` is blank).
- `FRONTEND_PORT` — Host port mapped to Nginx (`3000` by default).

Never commit `.env` files or API keys. `.gitignore` and `.dockerignore` explicitly exclude `.env` and `.env.*` while preserving `.env.example`.

---

## 3. Containerized Deployment (Docker Compose)

Build and launch the full stack with healthcheck-ordered startup:

```bash
docker compose up --build -d
```

Verify service health status:

```bash
docker compose ps
```

Check individual health endpoints:
- Frontend UI: `http://localhost:3000` (Nginx health: `http://localhost:3000/nginx-health`)
- Backend Gateway: `http://localhost:5000/api/health`
- AI Recommendation Service: `http://localhost:8000/health`

Shut down services (preserving MongoDB volume `mongodb_data`):

```bash
docker compose down
```

---

## 4. Automated CI/CD & Pre-Deployment Verification

GitHub Actions (`.github/workflows/ci.yml`) runs three verification jobs on every push and pull request:

1. **`python-qa`**: Installs `requirements-dev.txt`, executes `python tests/run_all_qa_tests.py` (48/48 QA checks including deployment configuration parity), and runs `pytest tests/ -v`.
2. **`backend-tests`**: Installs `backend` dependencies via `npm ci` and executes `npm test` (`node --test tests/*.test.js`).
3. **`frontend-check`**: Installs `frontend` dependencies via `npm ci`, runs `npm run lint` (Oxlint), and builds the production bundle (`npm run build`).
