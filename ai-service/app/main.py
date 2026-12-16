"""
FastAPI Application for F-096 AI Recommendation Service.
Provides RESTful endpoints for health checks, model status, technology stack metadata,
Random Forest recommendations, TreeSHAP explainability, and resume parsing with skill extraction.
"""

import json
import hashlib
import hmac
import logging
import os
import re
import sys
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional
from urllib.parse import urlsplit
from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Form, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pydantic import ValidationError

# Ensure repository root is on sys.path so 'model' package is always resolvable
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from .schemas import (
    StudentProfileRequest,
    RecommendationResponse,
    StackExplanationResponse,
    ExplanationRequest,
    ResumeParseResponse,
)
from app.resume.parser import DEFAULT_MAX_FILE_SIZE_BYTES
from model.recommendation.predictor import TechStackPredictor
from model.recommendation.artifacts import (
    MODEL_ARTIFACT_CHECKSUM_ENV as ARTIFACT_CHECKSUM_ENV_BY_FILE,
    MODEL_ARTIFACT_FILES,
)
from model.recommendation.tech_stacks import TECH_STACK_CATALOG
from model.explainability import ShapExplainer, RecommendationExplainer
from app.resume import (
    extract_text_from_file,
    LLMResumeExtractor,
    merge_resume_with_manual,
)

logger = logging.getLogger("uvicorn.error")
MODEL_ARTIFACT_DIR = PROJECT_ROOT / "model" / "saved_models"
REQUIRED_MODEL_ARTIFACTS = tuple(
    MODEL_ARTIFACT_DIR / filename for filename in MODEL_ARTIFACT_FILES
)
MODEL_ARTIFACT_CHECKSUM_ENV = tuple(
    ARTIFACT_CHECKSUM_ENV_BY_FILE[filename] for filename in MODEL_ARTIFACT_FILES
)


def _configured_cors_origins() -> list[str]:
    origins = []
    for configured in os.getenv("AI_CORS_ORIGINS", "").split(","):
        origin = configured.strip()
        if not origin:
            continue
        parsed = urlsplit(origin)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.path not in {"", "/"}
            or parsed.query
            or parsed.fragment
            or parsed.username
            or parsed.password
        ):
            raise RuntimeError("AI_CORS_ORIGINS must contain exact HTTP(S) origins.")
        try:
            parsed.port
        except ValueError as error:
            raise RuntimeError("AI_CORS_ORIGINS contains an invalid port.") from error
        origins.append(f"{parsed.scheme}://{parsed.netloc}")
    return list(dict.fromkeys(origins))


def _missing_model_artifacts() -> list[str]:
    return [path.name for path in REQUIRED_MODEL_ARTIFACTS if not path.is_file()]


def _unverified_model_artifacts() -> list[str]:
    unverified = []
    for path, environment_key in zip(REQUIRED_MODEL_ARTIFACTS, MODEL_ARTIFACT_CHECKSUM_ENV):
        expected = os.getenv(environment_key, "")
        if not re.fullmatch(r"[a-fA-F0-9]{64}", expected):
            unverified.append(path.name)
            continue

        digest = hashlib.sha256()
        try:
            with path.open("rb") as artifact:
                for chunk in iter(lambda: artifact.read(1024 * 1024), b""):
                    digest.update(chunk)
        except OSError:
            unverified.append(path.name)
            continue
        if not hmac.compare_digest(digest.hexdigest(), expected.lower()):
            unverified.append(path.name)
    return unverified


def _require_model_ready() -> None:
    if not getattr(app.state, "model_ready", False):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "MODEL_NOT_READY",
                "message": "Approved model artifacts are unavailable or failed to load.",
            },
        )


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Loads only approved artifacts; service startup must never trigger model training."""
    application.state.model_ready = False
    missing = _missing_model_artifacts()
    if missing:
        logger.warning("AI model not ready; missing required artifacts: %s", ", ".join(missing))
    else:
        unverified = _unverified_model_artifacts()
        if unverified:
            logger.warning(
                "AI model not ready; artifact checksums are missing or mismatched: %s",
                ", ".join(unverified),
            )
        else:
            try:
                TechStackPredictor.get_instance()
                ShapExplainer.get_instance()
                application.state.model_ready = True
            except Exception as error:
                logger.error("AI model initialization failed (%s)", type(error).__name__)
    yield


app = FastAPI(
    title="F-096 AI Service",
    description=(
        "Personalized AI Technology Stack Recommendation Microservice with "
        "TreeSHAP Explainability, Resume Parsing, and College ERP Integration."
    ),
    version="1.1.0",
    lifespan=lifespan,
)
app.state.model_ready = False


@app.middleware("http")
async def propagate_request_id(request, call_next):
    """Preserve safe gateway correlation IDs without logging request contents."""
    candidate = request.headers.get("x-request-id", "")
    request_id = candidate if re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", candidate) else str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-Id"] = request_id
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=_configured_cors_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["System"])
def health_check():
    """Preserved baseline health check endpoint."""
    return {"status": "ok", "service": "ai-service"}


@app.get("/ready", tags=["System"])
def readiness_check():
    """Reports whether approved recommendation and explainability artifacts loaded."""
    _require_model_ready()
    return {"status": "ready", "service": "ai-service"}


@app.get("/api/v1/model-info", tags=["Model"])
def get_model_info():
    """Returns metadata, accuracy, and active configuration of the trained model."""
    _require_model_ready()
    try:
        predictor = TechStackPredictor.get_instance()
        return {
            "status": "ready",
            "model_version": predictor.metadata.get("model_version", "1.0.0-rf"),
            "model_type": predictor.metadata.get("model_type", "RandomForestClassifier"),
            "created_at": predictor.metadata.get("created_at"),
            "metrics": predictor.metadata.get("metrics", {}),
            "num_features": len(predictor.feature_names),
            "target_classes": predictor.classes,
            "top_influential_features": predictor.metadata.get("top_features", [])[:5],
        }
    except Exception as error:
        logger.error("AI model metadata request failed (%s)", type(error).__name__)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "MODEL_NOT_READY",
                "message": "Approved model metadata is unavailable.",
            },
        ) from error


@app.get("/api/v1/tech-stacks", tags=["Catalog"])
def get_available_tech_stacks() -> Dict[str, Any]:
    """Returns the catalog of all 7 supported technology stack categories and details."""
    return {
        "count": len(TECH_STACK_CATALOG),
        "stacks": list(TECH_STACK_CATALOG.values()),
    }


@app.post(
    "/api/v1/recommend",
    response_model=RecommendationResponse,
    status_code=status.HTTP_200_OK,
    tags=["Recommendation"],
)
def recommend_tech_stack(
    profile: StudentProfileRequest,
    explain: bool = Query(False, description="When true, attaches TreeSHAP feature contributions and summary"),
) -> Dict[str, Any]:
    """
    Receives student profile input (academic scores, skills, interests, optional resume features)
    and returns top-K ranked tech-stack recommendations matching project data contracts.
    When explain=true, attaches SHAP TreeExplainer feature attributions and summary.
    """
    _require_model_ready()
    try:
        predictor = TechStackPredictor.get_instance()
    except Exception as error:
        logger.error("AI predictor initialization failed (%s)", type(error).__name__)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "MODEL_NOT_READY",
                "message": "The recommendation model is unavailable.",
            },
        ) from error

    # Convert Pydantic model to dict for preprocessor
    student_data = profile.model_dump()
    top_k = profile.top_k or 3

    # If resume_features were provided directly, blend them into student_data
    if profile.resume_features:
        student_data["resume_features"] = profile.resume_features

    try:
        result = predictor.predict_for_student(student_data, top_k=top_k)
    except Exception as error:
        logger.error("AI recommendation inference failed (%s)", type(error).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "INFERENCE_FAILED",
                "message": "Recommendation inference failed.",
            },
        ) from error

    # When explain is requested, compute TreeSHAP feature contributions
    if explain:
        try:
            explainer = ShapExplainer.get_instance()
            shap_exps = explainer.explain_student(student_data, top_k=top_k)
            shap_map = {item["stack_code"]: item["explanation"] for item in shap_exps}

            if result.get("primary_recommendation"):
                st_code = result["primary_recommendation"]["stack_code"]
                if st_code in shap_map:
                    result["primary_recommendation"]["explanation"] = shap_map[st_code]

            for item in result.get("alternative_recommendations", []):
                st_code = item["stack_code"]
                if st_code in shap_map:
                    item["explanation"] = shap_map[st_code]

            for item in result.get("all_ranked_stacks", []):
                st_code = item["stack_code"]
                if st_code in shap_map:
                    item["explanation"] = shap_map[st_code]
        except Exception as error:
            logger.error("AI recommendation explanation failed (%s)", type(error).__name__)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "code": "EXPLANATION_FAILED",
                    "message": "Recommendation explanation generation failed.",
                },
            ) from error

    result["recommendations"] = result.get("all_ranked_stacks", [])
    return result


@app.post(
    "/api/v1/recommend/explain",
    response_model=RecommendationResponse,
    status_code=status.HTTP_200_OK,
    tags=["Recommendation"],
)
def recommend_with_explanation(profile: StudentProfileRequest) -> Dict[str, Any]:
    """
    Convenience alias endpoint returning top-K recommendations with SHAP explanations.
    Equivalent to POST /api/v1/recommend?explain=true.
    """
    return recommend_tech_stack(profile=profile, explain=True)


@app.post(
    "/api/v1/explain",
    response_model=StackExplanationResponse,
    status_code=status.HTTP_200_OK,
    tags=["Explainability"],
)
def explain_tech_stack_recommendation(request: ExplanationRequest) -> Dict[str, Any]:
    """
    Computes exact TreeSHAP explainability insights for a student profile:
    baseConfidence, 1-2 sentence plain-English summaryText, top 5 positive factors,
    top 5 negative factors (with feature, label, value, shapValue), and learning prerequisites.
    Conforms directly to the frontend StackExplanation contract.
    """
    _require_model_ready()
    try:
        explainer = ShapExplainer.get_instance()
    except Exception as error:
        logger.error("TreeSHAP initialization failed (%s)", type(error).__name__)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "code": "MODEL_NOT_READY",
                "message": "The explanation model is unavailable.",
            },
        ) from error

    # Extract student data dictionary from request (handles nested profile or direct fields)
    if request.profile is not None:
        student_data = request.profile.model_dump()
    else:
        req_dict = request.model_dump()
        req_dict.pop("profile", None)
        req_dict.pop("stack_code", None)
        student_data = req_dict

    try:
        explanation = explainer.explain_recommendation(
            student_data,
            stack_code=request.stack_code,
            top_n=5,
        )
        return explanation
    except Exception as error:
        logger.error("TreeSHAP explanation failed (%s)", type(error).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "EXPLANATION_FAILED",
                "message": "Explanation generation failed.",
            },
        ) from error


@app.get(
    "/api/v1/explain/global-importance",
    tags=["Explainability"],
)
def get_global_shap_importance(top_n: int = Query(15, ge=1, le=48)) -> Dict[str, Any]:
    """
    Computes global feature importance across dataset samples via mean absolute SHAP value.
    Used for research paper publication analysis and model transparency reporting.
    """
    _require_model_ready()
    try:
        explainer = ShapExplainer.get_instance()
        importance = explainer.get_global_feature_importance(top_n=top_n)
        return {
            "top_n": top_n,
            "global_feature_importance": importance,
        }
    except Exception as error:
        logger.error("Global SHAP importance failed (%s)", type(error).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "EXPLANATION_FAILED",
                "message": "Global explanation calculation failed.",
            },
        ) from error


@app.post(
    "/api/v1/resume/parse",
    response_model=ResumeParseResponse,
    status_code=status.HTTP_200_OK,
    tags=["Resume Parsing"],
)
async def parse_student_resume(
    file: UploadFile = File(..., description="Uploaded resume file (PDF or DOCX)"),
    manual_profile: Optional[str] = Form(
        None,
        description="Optional JSON string of manual student profile inputs to merge (manual inputs win on conflict)",
    ),
) -> Dict[str, Any]:
    """
    Extracts technical skills, projects, and domain interests from an uploaded resume (PDF or DOCX).
    Enforces a 5MB size limit, detects empty or scanned files, runs LLM/deterministic taxonomy
    extraction, and maps competencies into the 48-feature schema merged with manual form inputs.
    
    PII Safety:
    Resume text is handled strictly in memory and is never logged or persisted.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must have a valid filename.",
        )

    # Read file buffer into memory
    try:
        contents = await file.read(DEFAULT_MAX_FILE_SIZE_BYTES + 1)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to read uploaded file buffer: {str(e)}",
        )
    if len(contents) > DEFAULT_MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="File exceeds maximum allowed limit of 5 MB.",
        )

    # Validate size & format and extract text
    try:
        text = extract_text_from_file(contents, file.filename)
    except ValueError as val_err:
        err_msg = str(val_err)
        if "exceeds maximum allowed limit" in err_msg:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=err_msg,
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=err_msg,
        )

    # Parse manual profile JSON if provided
    manual_data: Optional[Dict[str, Any]] = None
    if manual_profile:
        try:
            manual_data = StudentProfileRequest.model_validate(
                json.loads(manual_profile)
            ).model_dump(exclude_unset=True)
        except (json.JSONDecodeError, ValidationError) as json_err:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="manual_profile must be valid JSON matching the student profile schema.",
            ) from json_err

    # Perform extraction via LLM or deterministic fallback
    extractor = LLMResumeExtractor()
    extracted_result = extractor.extract(text)

    # Merge with manual inputs (manual inputs win on conflicts) and map to 48 features
    merged_profile, mapped_features, _ = merge_resume_with_manual(
        extracted=extracted_result,
        manual_profile=manual_data,
    )

    return {
        "filename": file.filename,
        "extraction_method": extracted_result.extraction_method,
        "extracted_skills": extracted_result.skills,
        "extracted_domains": extracted_result.domains,
        "projects_count": extracted_result.projects_count,
        "certifications_count": extracted_result.certifications_count,
        "experience_level": extracted_result.experience_level,
        "mapped_features": mapped_features,
        "merged_profile": merged_profile,
    }
