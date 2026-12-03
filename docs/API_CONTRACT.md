# F-096 API Contract

**Status:** Implemented MVP contract. The Express API is the only browser-facing service; FastAPI is an internal recommendation and resume-parsing dependency. Examples are synthetic and must not be treated as real student records.

## Trust and data rules

- The API accepts externally issued HS256 bearer tokens only. There are no registration, login, refresh, or token-issuance routes. `JWT_SECRET` must match the trusted issuer's secret and contain at least 32 UTF-8 bytes. Tokens require a non-empty `sub`, integer `iat` and `exp`, a valid signature, and a maximum age of 15 minutes.
- Protected records are scoped to the token `sub`; clients cannot select another user or submit ERP identity, grades, or trusted provenance.
- Profile skills submitted by the browser are stored as `SELF_REPORTED` and `UNVERIFIED`. Existing `ERP_COURSEWORK` and `RESUME_PARSED` skills are preserved when profile edits replace self-reported skills.
- No trusted institutional ERP connector is configured. `POST /api/profile/erp` returns `503 SERVICE_UNAVAILABLE`. Recommendations require a trusted ERP snapshot already linked to the authenticated user's profile. The development seed is explicitly synthetic and must not be used as real ERP evidence.
- Resume upload accepts one PDF or DOCX file of at most 5 MiB. Its bytes are held in memory for parsing and are not saved; parsed skill names, counts, filename, and file metadata are persisted.
- The backend sends no account ID, ERP ID, name, or raw resume to the recommendation endpoint. It sends a constant anonymous model identifier and canonical structured features.
- Production startup requires a 32-byte `JWT_SECRET` and explicitly configured exact `CORS_ORIGINS`. `JWT_ISSUER` and `JWT_AUDIENCE`, when configured from the trusted issuer contract, are verified.
- Express applies configurable in-memory per-IP limits: 120 API requests and 10 resume uploads per 15 minutes by default. These limits are per process; multi-replica deployments require a shared store or edge-gateway policy.

## Common response conventions

Success:

```json
{ "success": true, "data": {} }
```

Error:

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The request contains invalid fields.",
    "details": [],
    "requestId": "server-generated-id"
  }
}
```

List responses include `meta.pagination` with one-based `page`, `limit`, `total`, and `totalPages`. The default limit is 20; the maximum is 100. All student endpoints except health require `Authorization: Bearer <external-access-token>`.

Requests over the configured API or resume-upload limit receive HTTP `429` with the common error envelope and `RATE_LIMITED` code. `RateLimit` response headers indicate the current policy and retry window.

## Routes

### Health

All health probes are public:

- `GET /api/health/live` reports process liveness without dependency checks.
- `GET /api/health` preserves the legacy MongoDB-connected check.
- `GET /api/health/ready` returns `200` only when MongoDB and the AI model readiness endpoint both report ready; otherwise it returns `503`. The internal FastAPI `GET /ready` is `503` until its approved model, preprocessor, and metadata artifacts load.

The AI service's `GET /health` reports process liveness only. It is not a model-readiness signal.

When the required model artifacts are unavailable, recommendation, model-info, and SHAP endpoints return `503 MODEL_NOT_READY`. The AI service no longer asks its predictor to train during service startup or API inference. Model training remains a separate explicit model-owner operation.

### Profile

`GET /api/profile` returns `{ profile, erpData, resume }` for the authenticated subject, or `404` when profile setup is required.

`PUT /api/profile` creates or updates the subject's editable profile:

```json
{
  "displayName": "Example Student",
  "college": "Example Technical Institute",
  "skills": [{ "name": "JavaScript", "level": "INTERMEDIATE" }],
  "interests": [{ "domain": "Web Development", "priority": 1 }],
  "projectsCompleted": 1,
  "certificationsCount": 0,
  "preferences": {
    "preferredCareer": "Frontend Developer",
    "preferredDomains": ["Web Development"],
    "weeklyStudyHours": 8,
    "learningPace": "BALANCED"
  }
}
```

`skills` and `interests` are required arrays (maximum 50 and 20 items). `learningPace` is `SELF_PACED`, `BALANCED`, or `INTENSIVE`. Identity and provenance fields supplied in the request are ignored; skills become unverified self-reports, and interests become student-selected.

`POST /api/profile/erp` requests a trusted refresh. It currently returns `503 SERVICE_UNAVAILABLE` because no connector is configured.

`POST /api/profile/resume` accepts multipart form field `file` (PDF or DOCX, at most 5 MiB) and returns `201` with parsed resume metadata and a `mappedFeatures` object containing the AI service's 48 normalized feature values. The gateway builds a `manual_profile` from the authenticated profile and, only when linked, its trusted ERP snapshot; clients cannot submit or override this profile. Manual skills and positive manually entered project/certification counts take precedence over conflicting resume extraction. Resume-only skills and domains are retained when not already present.

The gateway forwards the file and generated `manual_profile` to FastAPI as multipart fields. Parsing completes before the response; original file bytes and `mappedFeatures` are not persisted. The map is returned only from the upload request for immediate integration use. Subsequent recommendations are derived from the stored profile, linked ERP snapshot, and parsed resume metadata. Invalid parser contracts, including a feature map that is not exactly 48 finite normalized values, return `502 UPSTREAM_SERVICE_ERROR`.

### Recommendations

`POST /api/recommendations` accepts optional generation preferences:

```json
{
  "options": {
    "requestedCount": 3,
    "preferredCareer": "Frontend Developer",
    "preferredDomains": ["Web Development"],
    "weeklyStudyHours": 8,
    "learningPace": "BALANCED"
  }
}
```

`requestedCount` must be an integer from 1 to 5. The backend reloads the caller's profile, trusted ERP snapshot, and parsed resume; browser-provided academic data is not accepted. A missing trusted ERP snapshot returns `422 VALIDATION_ERROR`. Successful generation returns `201` with `{ runId, generatedAt, items }` and persists every returned item.

`GET /api/recommendations` lists stored items and supports `page`, `limit`, and exact `category`. `GET /api/recommendations/:id`, `GET /api/recommendations/:id/explanation`, and `GET /api/recommendations/:id/roadmap` return only records owned by the caller; absent or unowned IDs return `404`.

A recommendation includes its `runId`, model metadata, stack, rank, reasons, optional explanation and roadmap, plus:

```json
{
  "modelScore": {
    "value": 82.4,
    "scale": "0_TO_100",
    "calibrationStatus": "UNCALIBRATED"
  },
  "confidence": {
    "value": null,
    "status": "UNCALIBRATED",
    "scale": "0_TO_1"
  }
}
```

The model's returned score is a probability-derived ranking score clamped by the predictor, not calibrated confidence or a likelihood of success. Keep the uncalibrated label wherever the score is displayed. Explanation factors contain SHAP attribution values on the model's probability output scale; they are not percentage-point score boosts. Roadmap phases and prerequisites come from model-service catalog output, and external resource URLs are limited to an HTTPS host allowlist.

### History

`GET /api/history` is paginated and returns one highest-ranked recommendation summary per generated run, newest first. Generation creates history automatically; there is no save/delete-history operation. Each entry includes `modelScore` separately from nullable `confidence`.

## Model input defaults and limitations

The backend derives academic subject scores only from matching subjects in the trusted ERP snapshot. When no subject matches a supported academic feature, the backend omits that field; FastAPI's request schema currently supplies `70.0` as its default. This is a model input default, not an observed student grade. The adapter always supplies actual ERP CGPA, branch, and semester. If the preprocessor receives missing features directly, it defaults CGPA to `7.0`, academic scores to `70.0`, and project count to `1`; these must not be presented as verified ERP or student data. Model inputs cap project and certification counts at 20 and 10 respectively.

The current model consumes selected domains, skills, matched academic scores, CGPA, branch/semester, project count, and certification count. During recommendation generation, case-insensitive duplicates are removed; manual skills and domains are retained first, with resume-only values appended. A positive manual project or certification count wins; when it is zero, the extracted resume count is used and bounded by the model limits. `preferredCareer`, `weeklyStudyHours`, and `learningPace` are persisted profile preferences but are not model features or roadmap-duration controls in this implementation.

The ERP connector is not implemented, so a fresh profile cannot generate a recommendation until a trusted ERP integration provisions a snapshot. The external token issuer is also outside this repository. These are deployment/integration requirements, not capabilities supplied by this MVP.

## Error codes

| HTTP | Code | Meaning |
|---:|---|---|
| 400 | `VALIDATION_ERROR` | Invalid body, query, or field. |
| 401 | `AUTHENTICATION_REQUIRED` | Missing, expired, malformed, or invalid bearer token. |
| 404 | `NOT_FOUND` | Profile or caller-owned resource not found. |
| 413 | `FILE_TOO_LARGE` | Resume exceeds the 5 MiB limit. |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | Resume is not PDF or DOCX. |
| 422 | `VALIDATION_ERROR` | A trusted ERP snapshot is unavailable or model inputs are rejected. |
| 502 | `UPSTREAM_SERVICE_ERROR` | Model or parser returned an invalid response. |
| 503 | `SERVICE_UNAVAILABLE` | Required service unavailable, ERP connector absent, or explanation unavailable. |
| 500 | `INTERNAL_ERROR` | Unexpected server failure; no stack trace or secret is returned. |
