"""
Import every model module here so that `Base.metadata` is fully populated
when Alembic's env.py does `from app.models import *; target_metadata = Base.metadata`.
Without this, Alembic autogenerate silently produces empty/incomplete migrations
for any model not imported somewhere before metadata is read — a very common
and confusing bug for teams new to Alembic.
"""
from app.models.user import User, Role, RefreshToken
from app.models.document import Document, Category
from app.models.extraction import Extraction, ProcessingQueue
from app.models.audit_log import AuditLog
from app.models.notification import Notification, Report

__all__ = [
    "User", "Role", "RefreshToken",
    "Document", "Category",
    "Extraction", "ProcessingQueue",
    "AuditLog",
    "Notification", "Report",
]
