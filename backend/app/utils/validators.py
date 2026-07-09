"""
Upload validation. Kept separate from the service so rules are easy to find
and unit-test in isolation.
"""
from fastapi import UploadFile, HTTPException, status

ALLOWED_CONTENT_TYPES = {
    "application/pdf": "pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
    "image/png": "png",
    "image/jpeg": "jpeg",
    "image/tiff": "tiff",
}

# 25 MB — generous for scanned multi-page docs, small enough to keep OCR
# workers from choking on a single oversized upload.
MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024


def validate_upload(file: UploadFile) -> str:
    """Returns the normalized file_type string (e.g. 'pdf') or raises HTTPException."""
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type '{file.content_type}'. "
                   f"Allowed: PDF, DOCX, PNG, JPEG, TIFF.",
        )
    return ALLOWED_CONTENT_TYPES[file.content_type]


def validate_file_size(size_bytes: int) -> None:
    if size_bytes > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"File exceeds maximum size of {MAX_FILE_SIZE_BYTES // (1024*1024)} MB.",
        )
