from fastapi import UploadFile, HTTPException, status
from sqlalchemy.orm import Session

from app.services.document_service import DocumentService, DocumentNotFoundError, DocumentAccessDeniedError
from app.schemas.document_schema import (
    DocumentUploadResponse, DocumentResponse, DocumentListResponse, DocumentDetailResponse,
)
from app.models.user import User


class DocumentController:
    def __init__(self, db: Session):
        self.service = DocumentService(db)

    def upload(self, file: UploadFile, current_user: User) -> DocumentUploadResponse:
        document = self.service.upload(file, current_user.id)
        return DocumentUploadResponse(id=document.id, original_filename=document.original_filename,
                                       status=document.status)

    def get(self, document_id, current_user: User) -> DocumentDetailResponse:
        try:
            document = self.service.get_document(document_id, current_user.id, current_user.role.name)
        except DocumentNotFoundError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
        except DocumentAccessDeniedError as exc:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))

        download_url = self.service.get_download_url(document)
        preview = (document.ocr_text or "")[:500] or None

        return DocumentDetailResponse(
            **DocumentResponse.model_validate(document).model_dump(),
            ocr_text_preview=preview,
            download_url=download_url,
        )

    def list(self, current_user: User, status_filter: str | None, category_id: int | None,
              page: int, page_size: int) -> DocumentListResponse:
        items, total = self.service.list_documents(
            requester_id=current_user.id, requester_role=current_user.role.name,
            status=status_filter, category_id=category_id, page=page, page_size=page_size,
        )
        return DocumentListResponse(
            total=total, page=page, page_size=page_size,
            items=[DocumentResponse.model_validate(d) for d in items],
        )
