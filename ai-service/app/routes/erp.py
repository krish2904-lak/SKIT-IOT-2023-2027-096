"""College ERP Integration routes (Mock/Interface layer)."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Body, Depends, HTTPException, status

from app.core.security import get_current_user
from app.schemas import ERPSyncRequest
from app.services.erp_service import ERPService

router = APIRouter(prefix="/api/v1/erp", tags=["ERP Integration"])
_erp_service = ERPService()


@router.get("/students/{student_id:path}", status_code=status.HTTP_200_OK)
def get_erp_student_record(student_id: str) -> Dict[str, Any]:
    """
    Retrieves institutional academic records and subject-wise marks for a student ID.
    Currently backed by `MockERPAdapter` (clearly marked `is_mock: true`).
    """
    try:
        return _erp_service.get_student_erp_record(student_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.post("/sync", status_code=status.HTTP_200_OK)
def sync_student_erp_record(
    payload: Optional[ERPSyncRequest] = Body(default=None),
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """
    Synchronizes the authenticated student's ERP snapshot into persistent storage
    and updates profile academic attributes.
    """
    ext_id = (payload.external_student_id if payload else None) or current_user.get("student_id")
    if not ext_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No student_id available for ERP synchronization.",
        )
    try:
        return _erp_service.sync_for_user(current_user["sub"], ext_id)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
