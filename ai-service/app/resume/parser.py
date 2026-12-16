"""
Document text extraction engine for student resumes.
Extracts clean plain text from PDF and DOCX file buffers with strict
file size enforcement, empty/scanned document detection, and PII protection.
"""

import io
import zipfile
from pathlib import Path
from typing import Optional
from pypdf import PdfReader
from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from lxml.etree import XMLSyntaxError

# Default file size limit: 5 MB
DEFAULT_MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024
MAX_DOCX_UNCOMPRESSED_BYTES = 20 * 1024 * 1024
MAX_DOCX_MEMBER_BYTES = 10 * 1024 * 1024
MAX_DOCX_ENTRIES = 2000
MAX_DOCX_COMPRESSION_RATIO = 100


def extract_text_from_file(
    file_bytes: bytes,
    filename: str,
    max_size_bytes: int = DEFAULT_MAX_FILE_SIZE_BYTES,
) -> str:
    """
    Extracts raw text content from uploaded PDF or DOCX file bytes.
    Enforces file size limit and detects empty or scanned (image-only) files.
    
    PII Safety:
    Resume text is processed strictly in-memory and is never logged to
    stdout/stderr, application logs, or persisted to local disk storage.
    """
    if not file_bytes or len(file_bytes) == 0:
        raise ValueError("Uploaded file is empty (0 bytes).")

    if len(file_bytes) > max_size_bytes:
        max_mb = max_size_bytes // (1024 * 1024)
        actual_mb = round(len(file_bytes) / (1024 * 1024), 2)
        raise ValueError(
            f"File size ({actual_mb} MB) exceeds maximum allowed limit of {max_mb} MB."
        )

    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return _extract_from_pdf(file_bytes)
    elif ext == ".docx":
        return _extract_from_docx(file_bytes)
    else:
        raise ValueError(
            f"Unsupported file format '{ext}'. Only PDF (.pdf) and Microsoft Word (.docx) files are supported."
        )


def _extract_from_pdf(file_bytes: bytes) -> str:
    """Extracts text pages from PDF bytes using pypdf."""
    header_offset = file_bytes.find(b"%PDF-", 0, min(len(file_bytes), 1024))
    eof_offset = file_bytes.rfind(b"%%EOF")
    if header_offset < 0 or eof_offset < max(0, len(file_bytes) - 1024):
        raise ValueError("PDF document is truncated or has an invalid signature.")

    try:
        reader = PdfReader(io.BytesIO(file_bytes))
    except Exception as e:
        raise ValueError(f"Failed to parse PDF document structure: {str(e)}")

    if len(reader.pages) == 0:
        raise ValueError("PDF document contains no pages.")

    extracted_pages = []
    for idx, page in enumerate(reader.pages):
        try:
            page_text = page.extract_text()
            if page_text:
                extracted_pages.append(page_text)
        except Exception:
            continue

    full_text = "\n".join(extracted_pages).strip()

    if not full_text or len(full_text) < 10:
        raise ValueError(
            "No extractable text found in PDF. The document may be empty, password-protected, "
            "or a scanned image-only PDF without OCR text layers."
        )

    return full_text


def _extract_from_docx(file_bytes: bytes) -> str:
    """Extracts text paragraphs and tables from DOCX bytes using python-docx."""
    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as archive:
            members = archive.infolist()
            if len(members) > MAX_DOCX_ENTRIES:
                raise ValueError("DOCX archive contains too many entries.")

            names = [member.filename for member in members]
            if len(names) != len(set(names)):
                raise ValueError("DOCX archive contains duplicate entries.")
            if "[Content_Types].xml" not in names or "word/document.xml" not in names:
                raise ValueError("DOCX archive is missing required document parts.")

            declared_total = 0
            for member in members:
                if member.flag_bits & 0x1:
                    raise ValueError("Encrypted DOCX archives are not supported.")
                if member.file_size > MAX_DOCX_MEMBER_BYTES:
                    raise ValueError("DOCX archive member exceeds the size limit.")
                declared_total += member.file_size
                if declared_total > MAX_DOCX_UNCOMPRESSED_BYTES:
                    raise ValueError("DOCX archive exceeds the expanded size limit.")
                if member.file_size and (
                    member.compress_size == 0
                    or member.file_size / member.compress_size > MAX_DOCX_COMPRESSION_RATIO
                ):
                    raise ValueError("DOCX archive compression ratio exceeds the limit.")

            actual_total = 0
            for member in members:
                with archive.open(member) as content:
                    while chunk := content.read(64 * 1024):
                        actual_total += len(chunk)
                        if actual_total > MAX_DOCX_UNCOMPRESSED_BYTES:
                            raise ValueError("DOCX archive exceeds the expanded size limit.")
            if actual_total != declared_total:
                raise ValueError("DOCX archive content size does not match its directory.")

        doc = Document(io.BytesIO(file_bytes))
    except ValueError:
        raise
    except (
        OSError,
        RuntimeError,
        zipfile.BadZipFile,
        KeyError,
        PackageNotFoundError,
        XMLSyntaxError,
        EOFError,
    ) as e:
        raise ValueError("Failed to parse DOCX document structure.") from e

    text_parts = []
    for paragraph in doc.paragraphs:
        p_text = paragraph.text.strip()
        if p_text:
            text_parts.append(p_text)

    for table in doc.tables:
        for row in table.rows:
            row_texts = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_texts:
                text_parts.append(" | ".join(row_texts))

    full_text = "\n".join(text_parts).strip()

    if not full_text or len(full_text) < 10:
        raise ValueError(
            "No extractable text found in DOCX. The document appears to be empty."
        )

    return full_text
