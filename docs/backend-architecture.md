# F-096 Backend Architecture

## Service boundaries

The Node.js/Express service is the browser-facing API gateway. It authenticates externally issued HS256 access tokens, validates student input, scopes profile data to the token subject, persists records in MongoDB, and calls the internal FastAPI service. The browser does not call FastAPI directly.

```text
React frontend
    │ HTTPS/REST + external bearer token
    ▼
Express API ───── MongoDB
    │
    ├── JSON ── FastAPI /api/v1/recommend?explain=true
    └── multipart file + manual_profile
                  ── FastAPI /api/v1/resume/parse
```

The AI service owns resume text extraction, deterministic/LLM skill parsing, manual-versus-resume merging for the 48-feature map, Random Forest recommendations, and SHAP explanations. Express owns API authentication/authorization, persisted profiles and resume metadata, recommendation history, and frontend-compatible response mapping.

## Request flows

### Profile and recommendation

1. Express validates an external access token and uses its `sub` to find the student's profile.
2. The profile's linked ERP snapshot and parsed resume metadata are loaded from MongoDB, with ownership constraints.
3. Express maps trusted ERP subject names to supported academic feature scores, and merges skills/domains. Manual skills/domains are first; resume-only values are appended. Positive manual project and certification counts take precedence.
4. The gateway sends an anonymous structured payload to FastAPI. It excludes account IDs, names, and ERP identifiers.
5. Express validates the recommendation response, maps candidates and SHAP/roadmap details to the public API shape, and persists the generated run.

### Resume upload

1. Authenticated `POST /api/profile/resume` accepts one in-memory PDF or DOCX up to 5 MiB. Empty, unsupported, or oversized uploads are rejected.
2. Express loads the caller's profile and its linked ERP snapshot, if any. It constructs a `manual_profile` from the saved profile and trusted ERP values; client-supplied manual overrides are not accepted.
3. Express forwards the file and JSON `manual_profile` multipart fields to FastAPI `POST /api/v1/resume/parse`.
4. The gateway checks extracted fields, the merged profile, and the 48 finite normalized feature values. It persists only parsed metadata and skill/domain/count data; it does not persist the file bytes or feature vector.
5. The upload response includes the validated `mappedFeatures` object for immediate frontend use. Later recommendation requests use the stored profile and parsed resume metadata.

## Backend layout

```text
backend/src/
├── config/          Environment and service configuration
├── controllers/     Authenticated HTTP request handlers
├── middleware/      Authentication, validation, and error handling
├── models/          Mongoose profile, ERP, resume, and recommendation models
├── routes/          Express API route registration
└── services/        FastAPI adapters and recommendation mapping
```

## Configuration and dependencies

- `MONGODB_URI`: MongoDB connection string.
- `JWT_SECRET`: shared with the external HS256 token issuer; at least 32 UTF-8 bytes.
- `AI_SERVICE_URL`: internal FastAPI base URL.
- `AI_SERVICE_TIMEOUT_MS`: upstream request timeout.
- `CORS_ORIGINS`: allowed frontend origins.

No registration/login/token-issuance or institutional ERP connector is implemented in this repository. A trusted ERP record must already be linked to a profile before recommendations can be generated. The API returns `503` for ERP refresh until an approved connector is configured.

## Failure handling and privacy

Request schemas and uploads are bounded before processing. FastAPI timeouts/unavailability are returned as service errors; malformed upstream payloads are reported as gateway errors, not success-shaped fallback data. Resume bytes exist only in memory during the request. Persisted resume data is scoped to the owning profile and excludes raw document text and the mapped feature vector.

See [API_CONTRACT.md](API_CONTRACT.md) for routes, request/response shapes, and error codes, and [the backend README](../backend/README.md) for local setup and test commands.
