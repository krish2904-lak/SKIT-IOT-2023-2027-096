"""System health, model diagnostics, and technology stack catalog routes."""

from typing import Any, Dict
from fastapi import APIRouter

from app.core.config import settings
from app.db import check_db_health
from model.recommendation.predictor import TechStackPredictor
from model.recommendation.tech_stacks import TECH_STACK_CATALOG

router = APIRouter()


@router.get("/health", tags=["System"])
def health_check() -> Dict[str, Any]:
    """Preserved baseline health check endpoint for gateway and QA compatibility."""
    return {"status": "ok", "service": "ai-service"}


@router.get("/api/v1/health/details", tags=["System"])
def health_check_details() -> Dict[str, Any]:
    """Extended health endpoint reporting relational database and ERP adapter status."""
    db_ok = check_db_health()
    return {
        "status": "ok",
        "service": "ai-service",
        "version": settings.version,
        "database": "connected" if db_ok else "unavailable",
        "erp_mode": settings.erp_mode,
    }


@router.get("/api/v1/model-info", tags=["Model"])
def get_model_info() -> Dict[str, Any]:
    """Returns metadata, accuracy, and active configuration of the trained model."""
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
    except Exception as e:
        return {
            "status": "not_loaded",
            "error": str(e),
            "instruction": "Run `python -m model.training.train` to train and serialize the model.",
        }


@router.get("/api/v1/model/info", tags=["Model"])
def get_gateway_model_info() -> Dict[str, Any]:
    """
    Gateway-facing model status endpoint returning model version, feature count,
    and supported technology stack list.
    """
    stack_list = [
        {
            "id": meta["id"],
            "stack_code": meta["stack_code"],
            "title": meta["title"],
            "category": meta["category"],
        }
        for meta in TECH_STACK_CATALOG.values()
    ]
    try:
        predictor = TechStackPredictor.get_instance()
        return {
            "status": "ready",
            "model_version": predictor.metadata.get("model_version", "1.0.0-rf"),
            "model_type": predictor.metadata.get("model_type", "RandomForestClassifier"),
            "feature_count": len(predictor.feature_names),
            "num_features": len(predictor.feature_names),
            "stack_list": stack_list,
            "target_classes": predictor.classes,
            "metrics": predictor.metadata.get("metrics", {}),
        }
    except Exception as e:
        return {
            "status": "not_loaded",
            "model_version": None,
            "feature_count": 48,
            "stack_list": stack_list,
            "error": str(e),
        }


@router.get("/api/v1/tech-stacks", tags=["Catalog"])
def get_available_tech_stacks() -> Dict[str, Any]:
    """Returns the catalog of all 7 supported technology stack categories and details."""
    return {
        "count": len(TECH_STACK_CATALOG),
        "stacks": list(TECH_STACK_CATALOG.values()),
    }
