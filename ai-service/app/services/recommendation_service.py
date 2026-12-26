"""Service layer orchestrating ML recommendations, TreeSHAP explanations, and history persistence."""

from typing import Any, Dict, Optional
from fastapi import HTTPException, status

from app.core.logging import logger
from app.db.models import RecommendationHistoryRepository
from model.explainability import ShapExplainer
from model.recommendation.predictor import TechStackPredictor


class RecommendationService:
    """Executes tech-stack ranking, TreeSHAP attributions, and optional history recording."""

    @staticmethod
    def recommend(
        student_data: Dict[str, Any],
        top_k: int = 3,
        explain: bool = False,
        user: Optional[Dict[str, Any]] = None,
        save_history: bool = False,
    ) -> Dict[str, Any]:
        try:
            predictor = TechStackPredictor.get_instance()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Recommendation model unavailable: {str(e)}",
            )

        try:
            result = predictor.predict_for_student(student_data, top_k=top_k)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Inference error: {str(e)}",
            )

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
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"SHAP explanation generation error: {str(e)}",
                )

        result["recommendations"] = result.get("all_ranked_stacks", [])

        # Persist recommendation history when explicitly requested or user is authenticated with save_history
        if save_history or (user and user.get("sub")):
            uid = user["sub"] if user else None
            if uid:
                saved = RecommendationHistoryRepository.save_record(
                    user_id=uid,
                    student_id=str(student_data.get("student_id") or user.get("student_id") or "STUDENT"),
                    request_snapshot={
                        "cgpa": student_data.get("cgpa"),
                        "interests": student_data.get("interests", []),
                        "skills_count": len(student_data.get("skills", [])),
                        "top_k": top_k,
                    },
                    response_payload=result,
                    explain_included=explain,
                )
                result["history_id"] = saved["id"]

        logger.info(
            "Recommendation generated (primary=%s, explain=%s)",
            (result.get("primary_recommendation") or {}).get("stack_code"),
            explain,
        )
        return result
