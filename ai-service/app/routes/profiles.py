"""Authenticated student profile, skills, interests, and AI profile analysis routes."""

from typing import Any, Dict
from fastapi import APIRouter, Depends, status

from app.core.security import get_current_user
from app.schemas import InterestsUpdateRequest, ProfileUpdateRequest, SkillsUpdateRequest
from app.services.profile_service import ProfileService

router = APIRouter(prefix="/api/v1/profiles", tags=["Student Profiles"])


@router.get("/me", status_code=status.HTTP_200_OK)
def get_my_profile(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Returns the authenticated student's profile, skills, interests, and latest ERP snapshot."""
    return ProfileService.get_profile(
        user_id=current_user["sub"],
        student_id=current_user.get("student_id"),
    )


@router.put("/me", status_code=status.HTTP_200_OK)
def update_my_profile(
    payload: ProfileUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Updates student profile fields (branch, semester, CGPA, projects, goals, learning pace)."""
    return ProfileService.update_profile(current_user["sub"], payload.model_dump())


@router.put("/me/skills", status_code=status.HTTP_200_OK)
def update_my_skills(
    payload: SkillsUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Normalizes and persists declared technical skills for the authenticated student."""
    return ProfileService.update_skills(
        current_user["sub"],
        [s.model_dump() for s in payload.skills],
    )


@router.put("/me/interests", status_code=status.HTTP_200_OK)
def update_my_interests(
    payload: InterestsUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Normalizes and persists declared career interest domains for the authenticated student."""
    return ProfileService.update_interests(
        current_user["sub"],
        [i.model_dump() for i in payload.interests],
    )


@router.get("/me/analysis", status_code=status.HTTP_200_OK)
def analyze_my_profile(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Computes AI readiness score, skill coverage, academic standing, and TF-IDF stack similarities."""
    return ProfileService.analyze_profile(current_user["sub"])
