"""
Service layer for resume ingestion, extraction, feature mapping, and PII-safe metadata persistence.
Unifies legacy /api/v1/resume/parse (PDF/DOCX) and modern /api/v1/resume/extract (PDF/DOCX/TXT/text).
"""

import json
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
from fastapi import HTTPException, Request, UploadFile, status

from app.core.logging import logger
from app.db.models import ResumeMetadataRepository, StudentProfileRepository
from app.resume import (
    extract_text_from_file as legacy_extract_text_from_file,
    LLMResumeExtractor,
    merge_resume_with_manual as legacy_merge_resume_with_manual,
)
from model.resume.parser import extract_text_from_file as unified_extract_text_from_file
from model.resume.extractor import LLMExtractor
from model.resume.mapper import ResumeFeatureMapper


class ResumeService:
    """Encapsulates resume text extraction, competency extraction, and 48-feature mapping."""

    @staticmethod
    async def parse_legacy_upload(
        file: UploadFile,
        manual_profile: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Backward-compatible handler for POST /api/v1/resume/parse (PDF & DOCX only)."""
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file must have a valid filename.",
            )

        try:
            contents = await file.read()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to read uploaded file buffer: {str(e)}",
            )

        try:
            text = legacy_extract_text_from_file(contents, file.filename)
        except ValueError as val_err:
            err_msg = str(val_err)
            if "exceeds maximum allowed limit" in err_msg:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=err_msg,
                )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=err_msg,
            )

        manual_data: Optional[Dict[str, Any]] = None
        if manual_profile:
            try:
                manual_data = json.loads(manual_profile)
            except json.JSONDecodeError as json_err:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid manual_profile JSON string: {str(json_err)}",
                )

        extractor = LLMResumeExtractor()
        extracted_result = extractor.extract(text)
        merged_profile, mapped_features, _ = legacy_merge_resume_with_manual(
            extracted=extracted_result,
            manual_profile=manual_data,
        )

        logger.info("Legacy resume parse completed (method=%s, skills=%d)", extracted_result.extraction_method, len(extracted_result.skills))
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

    @staticmethod
    async def extract_request_text(
        request: Request,
        file: Optional[UploadFile] = None,
        text: Optional[str] = None,
        manual_profile: Optional[str] = None,
    ) -> Tuple[str, Optional[Dict[str, Any]], Dict[str, Any]]:
        """
        Extracts raw text and optional manual profile across multipart uploads (.pdf/.docx/.txt)
        and JSON text payloads. Enforces 415, 413, and 422 HTTP error contracts.
        """
        content_type = request.headers.get("content-type", "").lower()
        raw_text: Optional[str] = None
        manual_data: Optional[Dict[str, Any]] = None
        file_meta: Dict[str, Any] = {
            "file_name": "pasted_text.txt",
            "content_type": "text/plain",
            "size_bytes": 0,
        }

        if "application/json" in content_type:
            try:
                body = await request.json()
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Malformed JSON request body: {str(e)}",
                )
            if not isinstance(body, dict):
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Request body must be a JSON object.",
                )
            raw_text = body.get("text")
            manual_data = body.get("manual_profile")
            if manual_data is not None and not isinstance(manual_data, dict):
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="manual_profile in JSON body must be an object.",
                )
        else:
            if file is not None and file.filename:
                ext = Path(file.filename).suffix.lower()
                if ext not in {".pdf", ".docx", ".txt"}:
                    raise HTTPException(
                        status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                        detail=f"Unsupported file format '{ext}'. Only .pdf, .docx, and .txt files are accepted.",
                    )
                try:
                    contents = await file.read()
                except Exception as e:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail=f"Failed to read uploaded file buffer: {str(e)}",
                    )
                if len(contents) > 5 * 1024 * 1024:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail="File size exceeds maximum allowed limit of 5 MB.",
                    )
                if len(contents) == 0:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail="Uploaded file is empty (0 bytes).",
                    )
                file_meta = {
                    "file_name": Path(file.filename).name[:180],
                    "content_type": file.content_type or "application/octet-stream",
                    "size_bytes": len(contents),
                }
                try:
                    # Uses unified model.resume.parser supporting .pdf, .docx, AND .txt
                    raw_text = unified_extract_text_from_file(contents, file.filename)
                except ValueError as val_err:
                    msg = str(val_err)
                    if "exceeds maximum allowed limit" in msg:
                        raise HTTPException(
                            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            detail=msg,
                        )
                    if "Unsupported file format" in msg:
                        raise HTTPException(
                            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                            detail=msg,
                        )
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail=msg,
                    )
            elif text:
                raw_text = text

            if manual_profile:
                try:
                    manual_data = json.loads(manual_profile)
                except Exception as e:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail=f"Invalid manual_profile JSON: {str(e)}",
                    )

        if not raw_text or not str(raw_text).strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Either a valid non-empty 'file' or 'text' must be provided.",
            )

        clean_text = str(raw_text).strip()
        text_bytes = len(clean_text.encode("utf-8"))
        if text_bytes > 5 * 1024 * 1024:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="Input resume text exceeds maximum allowed limit of 5 MB.",
            )
        if file_meta["size_bytes"] == 0:
            file_meta["size_bytes"] = text_bytes

        return clean_text, manual_data, file_meta

    @staticmethod
    async def extract_and_map(
        request: Request,
        file: Optional[UploadFile] = None,
        text: Optional[str] = None,
        manual_profile: Optional[str] = None,
        user: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        clean_text, manual_data, file_meta = await ResumeService.extract_request_text(
            request=request,
            file=file,
            text=text,
            manual_profile=manual_profile,
        )

        extractor = LLMExtractor()
        extracted_result = extractor.extract(clean_text)

        mapper = ResumeFeatureMapper()
        merged_profile, mapped_features, confidences, _ = mapper.merge_and_map(
            extracted=extracted_result,
            manual_profile=manual_data,
        )

        # Persist sanitized metadata only when authenticated student has a profile
        if user and user.get("sub"):
            profile = StudentProfileRepository.get_by_user_id(user["sub"])
            if profile:
                ResumeMetadataRepository.save_metadata(
                    profile_id=profile["id"],
                    file_name=file_meta["file_name"],
                    content_type=file_meta["content_type"],
                    size_bytes=file_meta["size_bytes"],
                    extraction_method=extracted_result.extraction_method,
                    extracted_skills=[s.model_dump() for s in extracted_result.skills],
                    extracted_domains=extracted_result.domains,
                    projects_count=extracted_result.projects_count,
                    certifications_count=extracted_result.certifications_count,
                    cgpa_hint=extracted_result.cgpa_hint,
                )

        logger.info(
            "Resume extraction completed (method=%s, skills=%d, domains=%d)",
            extracted_result.extraction_method,
            len(extracted_result.skills),
            len(extracted_result.domains),
        )

        return {
            "extraction_method": extracted_result.extraction_method,
            "extracted_skills": extracted_result.skills,
            "extracted_domains": extracted_result.domains,
            "projects_count": extracted_result.projects_count,
            "certifications_count": extracted_result.certifications_count,
            "cgpa_hint": extracted_result.cgpa_hint,
            "experience_level": extracted_result.experience_level,
            "mapped_features": mapped_features,
            "confidences": confidences,
            "merged_profile": merged_profile,
        }
