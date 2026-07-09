from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.middlewares.auth_middleware import get_current_user
from app.services.search_service import SearchService
from app.schemas.search_schema import SearchResponse
from app.models.user import User

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("", response_model=SearchResponse)
def search_documents(
    q: str = Query(..., min_length=1, max_length=500),
    mode: str = Query("fulltext", pattern="^(fulltext|semantic)$"),
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = SearchService(db)
    if mode == "semantic":
        results = service.semantic_search(
            query=q, requester_id=current_user.id, requester_role=current_user.role.name, limit=limit,
        )
    else:
        results = service.fulltext_search(
            query=q, requester_id=current_user.id, requester_role=current_user.role.name, limit=limit,
        )
    return SearchResponse(query=q, mode=mode, total=len(results), results=results)
