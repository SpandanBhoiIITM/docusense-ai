from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.middlewares.auth_middleware import get_current_user
from app.services.document_service import DocumentService
from app.schemas.dashboard_schema import DashboardSummaryResponse, DashboardCountsResponse, CategoryBreakdownItem
from app.models.document import Document, Category
from app.models.user import User

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    counts = DocumentService(db).dashboard_counts(current_user.id, current_user.role.name)

    scoped_user_id = None if current_user.role.name in ("admin", "manager") else current_user.id
    stmt = (
        select(Category.name, func.count(Document.id))
        .join(Document, Document.category_id == Category.id)
        .group_by(Category.name)
    )
    if scoped_user_id is not None:
        stmt = stmt.where(Document.uploaded_by == scoped_user_id)
    breakdown_rows = db.execute(stmt).all()

    return DashboardSummaryResponse(
        counts=DashboardCountsResponse(**counts),
        category_breakdown=[CategoryBreakdownItem(category=name, count=count) for name, count in breakdown_rows],
    )
