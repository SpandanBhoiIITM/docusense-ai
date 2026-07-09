"""
Idempotent seed script for reference data (roles, categories) that must exist
before the app can function — e.g. AuthService.signup() looks up the
'analyst' role and will raise a RuntimeError if it's missing.

Run with: python -m app.database.seed
Safe to run repeatedly (checks existence before inserting) — including as a
post-deploy step in CI/CD.
"""
import logging

from app.database.session import SessionLocal
from app.models.user import Role
from app.models.document import Category

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ROLES = [
    ("admin", "Full system access, user & role management, audit logs"),
    ("manager", "Team-level document access, approve/reject extractions, reports"),
    ("analyst", "Upload and process own documents, view own results"),
    ("viewer", "Read-only access to documents and dashboards"),
]

CATEGORIES = [
    ("invoice", "Vendor invoices and billing documents"),
    ("contract", "Legal agreements and contracts"),
    ("resume", "Candidate resumes and CVs"),
    ("purchase_order", "Purchase orders"),
    ("insurance_claim", "Insurance claim forms"),
    ("tax_document", "Tax filings and related documents"),
    ("bank_statement", "Bank account statements"),
    ("medical_report", "Medical reports and records"),
    ("legal_agreement", "General legal agreements"),
    ("others", "Uncategorized or unrecognized documents"),
]


def run_seed() -> None:
    db = SessionLocal()
    try:
        existing_roles = {r.name for r in db.query(Role).all()}
        for name, description in ROLES:
            if name not in existing_roles:
                db.add(Role(name=name, description=description))
                logger.info("Seeding role: %s", name)

        existing_categories = {c.name for c in db.query(Category).all()}
        for name, description in CATEGORIES:
            if name not in existing_categories:
                db.add(Category(name=name, description=description))
                logger.info("Seeding category: %s", name)

        db.commit()
        logger.info("Seed complete.")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
