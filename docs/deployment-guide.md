# Deployment & CI/CD Verification Guide

**Author & Deployment Lead:** Saloni Jain (Data, Testing & Deployment)  
**Project ID:** SKIT/DS/2023-2027/CSE-F-096  
**Last Updated:** December 26, 2026  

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

## 3. Containerized Deployment (Docker Compose) & Reverse Proxy

Nginx (`frontend/nginx.conf`) serves the Vite production bundle with SPA fallback, sets `client_max_body_size 6m` (supporting 5 MB resume uploads with multipart overhead), enforces baseline security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), and reverse-proxies `/api/` to `backend:5000` and `/ai/` to `ai-service:8000`.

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

GitHub Actions (`.github/workflows/ci.yml`) runs four verification jobs on every push and pull request:

1. **`python-qa`**: Installs `requirements-dev.txt`, executes `python tests/run_all_qa_tests.py` (55/55 QA checks including deployment configuration parity and service startup smoke tests), and runs `pytest tests/ -v`.
2. **`backend-tests`**: Installs `backend` dependencies via `npm ci` and executes `npm test` (`node --test tests/*.test.js` covering health endpoints, error middleware, and Mongoose models).
3. **`frontend-check`**: Installs `frontend` dependencies via `npm ci`, runs `npm run lint` (Oxlint), executes `npm test` (`frontend/tests/skillMatchUtils.test.ts`), and builds the production bundle (`npm run build`).
4. **`docker-and-smoke`**: Validates `docker-compose.yml` via `docker compose config -q`, builds all service container images via `docker compose build`, and runs `python scripts/verify_deployment.py --mode=inprocess`.

### Smoke Verification Commands

Run the FastAPI lifespan & endpoint smoke suite without starting external containers:

```bash
python scripts/verify_deployment.py --mode=inprocess
```

Probe live running Docker Compose containers over HTTP:

```bash
python scripts/verify_deployment.py --mode=live --ai-url http://127.0.0.1:8000 --backend-url http://127.0.0.1:5000 --frontend-url http://127.0.0.1:3000
```
