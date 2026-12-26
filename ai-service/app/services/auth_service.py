"""Authentication service handling student registration, login, and JWT issuance."""

import sqlite3
from typing import Any, Dict
from fastapi import HTTPException, status

from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import StudentProfileRepository, UserRepository


class AuthService:
    """Service layer for user account registration and credential verification."""

    @staticmethod
    def register(
        email: str,
        password: str,
        full_name: str,
        student_id: str,
        branch: str = "CSE (IoT)",
        semester: int = 6,
    ) -> Dict[str, Any]:
        try:
            pw_hash = hash_password(password)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))

        try:
            user = UserRepository.create_user(
                email=email,
                password_hash=pw_hash,
                full_name=full_name,
                student_id=student_id,
                role="student",
            )
        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email or student_id already exists.",
            )

        profile = StudentProfileRepository.get_or_create_for_user(
            user_id=user["id"],
            student_id=user["student_id"],
            branch=branch,
            semester=semester,
        )
        token = create_access_token(
            subject=user["id"],
            role=user["role"],
            student_id=user["student_id"],
        )
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": user,
            "profile": profile,
        }

    @staticmethod
    def login(email: str, password: str) -> Dict[str, Any]:
        user_row = UserRepository.get_by_email(email)
        if not user_row or not verify_password(password, user_row["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        user = {
            "id": user_row["id"],
            "email": user_row["email"],
            "full_name": user_row["full_name"],
            "student_id": user_row["student_id"],
            "role": user_row["role"],
            "created_at": user_row["created_at"],
        }
        token = create_access_token(
            subject=user["id"],
            role=user["role"],
            student_id=user["student_id"],
        )
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": user,
        }

    @staticmethod
    def get_me(user_id: str) -> Dict[str, Any]:
        user = UserRepository.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        return user
