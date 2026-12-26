"""Recommendation generation, resume-driven recommendation, and history routes."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status

from app.core.security import get_current_user, get_optional_user
from app.db.models import RecommendationHistoryRepository
from app.schemas import RecommendationResponse, StudentProfileRequest
from app.services.profile_service import ProfileService
from app.services.recommendation_service import RecommendationService
from app.services.resume_service import ResumeService

router = APIRouter(tags=["Recommendation"])


@router.post(
    "/api/v1/recommend",
    response_model=RecommendationResponse,
    status_code=status.HTTP_200_OK,
)
def recommend_tech_stack(
    profile: StudentProfileRequest,
    explain: bool = Query(False, description="When true, attaches TreeSHAP feature contributions and summary"),
    save_history: bool = Query(False, description="When true and authenticated, persists recommendation history"),
    user: Optional[Dict[str, Any]] = Depends(get_optional_user),
) -> Dict[str, Any]:
    """
    Receives student profile input (academic scores, skills, interests, optional resume features)
    and returns top-K ranked tech-stack recommendations with matched/missing skills and learning paths.
    """
    student_data = profile.model_dump()
    top_k = profile.top_k or 3
    if profile.resume_features:
        student_data["resume_features"] = profile.resume_features

    return RecommendationService.recommend(
        student_data=student_data,
        top_k=top_k,
        explain=explain,
        user=user,
        save_history=save_history,
    )


@router.post(
    "/api/v1/recommend/explain",
    response_model=RecommendationResponse,
    status_code=status.HTTP_200_OK,
)
def recommend_with_explanation(
    profile: StudentProfileRequest,
    user: Optional[Dict[str, Any]] = Depends(get_optional_user),
) -> Dict[str, Any]:
    """Convenience alias returning top-K recommendations with TreeSHAP explanations."""
    return recommend_tech_stack(profile=profile, explain=True, save_history=False, user=user)


@router.post(
    "/api/v1/recommend/from-resume",
    response_model=RecommendationResponse,
    status_code=status.HTTP_200_OK,
)
async def recommend_from_student_resume(
    request: Request,
    file: Optional[UploadFile] = File(None, description="Uploaded resume file (PDF, DOCX, or TXT)"),
    text: Optional[str] = Form(None, description="Pasted resume raw text"),
    manual_profile: Optional[str] = Form(None, description="Optional manual student profile JSON string"),
    explain: bool = Query(False, description="When true, attaches TreeSHAP feature contributions"),
    top_k: int = Query(3, ge=1, le=7, description="Number of top recommendations to return"),
    user: Optional[Dict[str, Any]] = Depends(get_optional_user),
) -> Dict[str, Any]:
    """
    End-to-end pipeline: extracts competencies from resume (file or text), merges with
    manual student profile inputs (manual wins on conflict), and returns ranked tech stacks.
    """
    extracted = await ResumeService.extract_and_map(
        request=request,
        file=file,
        text=text,
        manual_profile=manual_profile,
        user=user,
    )
    return RecommendationService.recommend(
        student_data=extracted["merged_profile"],
        top_k=top_k,
        explain=explain,
        user=user,
        save_history=bool(user),
    )


@router.post(
    "/api/v1/recommend/me",
    response_model=RecommendationResponse,
    status_code=status.HTTP_200_OK,
)
def recommend_for_authenticated_student(
    explain: bool = Query(True, description="Include TreeSHAP feature explanations"),
    top_k: int = Query(3, ge=1, le=7),
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """
    Generates and persists personalized recommendations directly from the authenticated
    student's stored profile, skills, interests, and synced ERP academic snapshot.
    """
    profile = ProfileService.get_profile(
        user_id=current_user["sub"],
        student_id=current_user.get("student_id"),
    )
    student_data = ProfileService.build_inference_payload(profile)
    return RecommendationService.recommend(
        student_data=student_data,
        top_k=top_k,
        explain=explain,
        user=current_user,
        save_history=True,
    )


@router.get("/api/v1/recommendations/history", status_code=status.HTTP_200_OK)
def list_recommendation_history(
    limit: int = Query(20, ge=1, le=100),
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Returns persisted recommendation history scoped to the authenticated student."""
    items = RecommendationHistoryRepository.list_for_user(current_user["sub"], limit=limit)
    return {"count": len(items), "history": items}


@router.get("/api/v1/recommendations/history/{record_id}", status_code=status.HTTP_200_OK)
def get_recommendation_history_item(
    record_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Returns a single persisted recommendation snapshot for the authenticated student."""
    item = RecommendationHistoryRepository.get_for_user(record_id, current_user["sub"])
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recommendation history record not found.",
        )
    return item


@router.delete("/api/v1/recommendations/history/{record_id}", status_code=status.HTTP_200_OK)
def delete_recommendation_history_item(
    record_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Deletes a recommendation history item owned by the authenticated student."""
    deleted = RecommendationHistoryRepository.delete_for_user(record_id, current_user["sub"])
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recommendation history record not found.",
        )
    return {"deleted": True, "id": record_id}
