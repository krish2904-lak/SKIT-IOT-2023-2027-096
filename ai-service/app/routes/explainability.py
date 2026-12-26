"""TreeSHAP explainability API routes."""

from typing import Any, Dict
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas import ExplanationRequest, StackExplanationResponse
from model.explainability import ShapExplainer

router = APIRouter(prefix="/api/v1/explain", tags=["Explainability"])


@router.post(
    "",
    response_model=StackExplanationResponse,
    status_code=status.HTTP_200_OK,
)
def explain_tech_stack_recommendation(request: ExplanationRequest) -> Dict[str, Any]:
    """
    Computes exact TreeSHAP explainability insights for a student profile:
    baseConfidence, summaryText, top 5 positive factors, top 5 negative factors,
    bridgeable remedies, and learning prerequisites.
    """
    try:
        explainer = ShapExplainer.get_instance()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"TreeSHAP explainability engine unavailable: {str(e)}",
        )

    if request.profile is not None:
        student_data = request.profile.model_dump()
    else:
        req_dict = request.model_dump()
        req_dict.pop("profile", None)
        req_dict.pop("stack_code", None)
        student_data = req_dict

    try:
        return explainer.explain_recommendation(
            student_data,
            stack_code=request.stack_code,
            top_n=5,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Explanation generation error: {str(e)}",
        )


@router.get("/global-importance", status_code=status.HTTP_200_OK)
def get_global_shap_importance(top_n: int = Query(15, ge=1, le=48)) -> Dict[str, Any]:
    """Computes global feature importance across dataset samples via mean absolute SHAP value."""
    try:
        explainer = ShapExplainer.get_instance()
        importance = explainer.get_global_feature_importance(top_n=top_n)
        return {
            "top_n": top_n,
            "global_feature_importance": importance,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Global SHAP calculation error: {str(e)}",
        )
