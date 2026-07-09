from io import BytesIO

import pytest
from fastapi import UploadFile, HTTPException

from app.utils.validators import validate_upload, validate_file_size, MAX_FILE_SIZE_BYTES


def _make_upload(content_type: str, filename: str = "test.pdf") -> UploadFile:
    return UploadFile(filename=filename, file=BytesIO(b"dummy"), headers={"content-type": content_type})


def test_pdf_is_accepted():
    upload = _make_upload("application/pdf")
    assert validate_upload(upload) == "pdf"


def test_png_is_accepted():
    upload = _make_upload("image/png", "scan.png")
    assert validate_upload(upload) == "png"


def test_unsupported_type_is_rejected():
    upload = _make_upload("application/zip", "archive.zip")
    with pytest.raises(HTTPException) as exc_info:
        validate_upload(upload)
    assert exc_info.value.status_code == 415


def test_file_within_limit_passes():
    validate_file_size(1024)  # should not raise


def test_file_exceeding_limit_is_rejected():
    with pytest.raises(HTTPException) as exc_info:
        validate_file_size(MAX_FILE_SIZE_BYTES + 1)
    assert exc_info.value.status_code == 413
