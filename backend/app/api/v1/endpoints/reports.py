from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.middlewares.rbac_middleware import require_roles
from app.services.report_service import ReportService
from app.schemas.report_schema import GenerateReportRequest, ReportResponse
from app.models.notification import Report
from app.models.user import User

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/generate", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
def generate_report(
    payload: GenerateReportRequest,
    # Viewers can't generate reports per the RBAC matrix.
    current_user: User = Depends(require_roles("admin", "manager", "analyst")),
    db: Session = Depends(get_db),
):
    if payload.file_format not in ("pdf", "xlsx"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="file_format must be 'pdf' or 'xlsx'")
    if payload.date_range_end < payload.date_range_start:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="date_range_end must be >= start")

    service = ReportService(db)
    report = service.generate(
        generated_by=current_user.id, report_type=payload.report_type, file_format=payload.file_format,
        start=payload.date_range_start, end=payload.date_range_end,
    )
    return ReportResponse(**ReportResponse.model_validate(report).model_dump(exclude={"download_url"}),
                           download_url=service.get_download_url(report))


@router.get("", response_model=list[ReportResponse])
def list_reports(
    current_user: User = Depends(require_roles("admin", "manager", "analyst")),
    db: Session = Depends(get_db),
):
    stmt = select(Report).where(Report.generated_by == current_user.id).order_by(Report.created_at.desc())
    reports = list(db.execute(stmt).scalars().all())
    service = ReportService(db)
    return [
        ReportResponse(**ReportResponse.model_validate(r).model_dump(exclude={"download_url"}),
                        download_url=service.get_download_url(r))
        for r in reports
    ]
