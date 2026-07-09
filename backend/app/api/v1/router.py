from fastapi import APIRouter

from app.api.v1.endpoints import auth, documents, search, dashboard, admin, reports, notifications

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(documents.router)
api_router.include_router(search.router)
api_router.include_router(dashboard.router)
api_router.include_router(admin.router)
api_router.include_router(reports.router)
api_router.include_router(notifications.router)
