"""Resume parsing and competency extraction API routes."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, File, Form, Request, UploadFile, status

from app.core.security import get_optional_user
from app.schemas import ResumeExtractResponse, ResumeParseResponse
from app.services.resume_service import ResumeService

router = APIRouter(prefix="/api/v1/resume", tags=["Resume Extraction"])


@router.post(
    "/parse",
    response_model=ResumeParseResponse,
    status_code=status.HTTP_200_OK,
)
async def parse_student_resume(
    file: UploadFile = File(..., description="Uploaded resume file (PDF or DOCX)"),
    manual_profile: Optional[str] = Form(
        None,
        description="Optional JSON string of manual student profile inputs to merge (manual inputs win on conflict)",
    ),
) -> Dict[str, Any]:
    """
    Legacy resume upload endpoint (PDF and DOCX). Preserved for 100% backward compatibility.
    """
    return await ResumeService.parse_legacy_upload(file=file, manual_profile=manual_profile)


@router.post(
    "/extract",
    response_model=ResumeExtractResponse,
    status_code=status.HTTP_200_OK,
)
async def extract_resume_competencies(
    request: Request,
    file: Optional[UploadFile] = File(None, description="Uploaded resume file (PDF, DOCX, or TXT)"),
    text: Optional[str] = Form(None, description="Pasted resume raw text"),
    manual_profile: Optional[str] = Form(None, description="Optional manual student profile JSON string"),
    user: Optional[Dict[str, Any]] = Depends(get_optional_user),
) -> Dict[str, Any]:
    """
    Extracts skills, domains, projects, certifications, and academic hints from a resume
    (PDF, DOCX, TXT, or pasted text). Maps to the 48-feature schema with per-field confidences.
    """
    return await ResumeService.extract_and_map(
        request=request,
        file=file,
        text=text,
        manual_profile=manual_profile,
        user=user,
    )
