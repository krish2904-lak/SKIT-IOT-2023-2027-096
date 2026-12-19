# Running the F-096 AI Service with Docker

**Author:** Nishant Kumawat (AI/ML Core Lead)  
**Dockerfile:** [`ai-service/Dockerfile`](../ai-service/Dockerfile)

---

## 1. Build Standalone AI Service Image

Run from the **repository root** (the Dockerfile copies `ai-service/` and `model/`):

```bash
docker build -f ai-service/Dockerfile -t f096-ai-service:latest .
```

The image pre-trains the Random Forest artifacts into `/app/model/saved_models/` during build, runs as non-root `appuser`, and exposes port `8000` with a `/health` check.

---

## 2. Run Container

Offline / deterministic mode (no external API keys required):

```bash
docker run --rm -p 8000:8000 --name f096-ai-service f096-ai-service:latest
```

Optional LLM-enhanced resume extraction mode (resume text is sent to the configured provider when set; falls back to `RuleBasedExtractor` on any failure):

```bash
docker run --rm -p 8000:8000 \
  -e GEMINI_API_KEY="your-key-here" \
  --name f096-ai-service f096-ai-service:latest
```

---

## 3. Verify Running Container

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/v1/model/info
```

Swagger UI: `http://127.0.0.1:8000/docs`

> For full multi-container orchestration (`mongodb` + `ai-service` + `backend` + `frontend`), see [`docs/deployment-guide.md`](deployment-guide.md) (`docker compose up --build -d`).
