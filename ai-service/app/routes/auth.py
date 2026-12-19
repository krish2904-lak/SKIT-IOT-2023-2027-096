"""Authentication routes for student registration, login, and identity inspection."""

from typing import Any, Dict
from fastapi import APIRouter, Depends, status

from app.core.security import get_current_user
from app.schemas import LoginRequest, RegisterRequest
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_student(payload: RegisterRequest) -> Dict[str, Any]:
    """Registers a new student account and initializes their profile."""
    return AuthService.register(
        email=payload.email,
        password=payload.password,
        full_name=payload.full_name,
        student_id=payload.student_id,
        branch=payload.branch or "CSE (IoT)",
        semester=payload.semester or 6,
    )


@router.post("/login", status_code=status.HTTP_200_OK)
def login_student(payload: LoginRequest) -> Dict[str, Any]:
    """Authenticates student credentials and issues an HS256 JWT Bearer token."""
    return AuthService.login(email=payload.email, password=payload.password)


@router.get("/me", status_code=status.HTTP_200_OK)
def get_authenticated_user(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Returns the currently authenticated student's account metadata."""
    return AuthService.get_me(current_user["sub"])
