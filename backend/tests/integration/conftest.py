"""
Integration tests run against a real Postgres instance (not SQLite) because
we use Postgres-specific types (UUID, JSONB) — SQLite would silently pass
tests that fail against real Postgres, which is worse than not testing at all.

Point DATABASE_URL_TEST at a disposable database, e.g. via docker-compose:
    docker compose up -d postgres
    createdb -h localhost -U docusense docusense_test
    DATABASE_URL_TEST=postgresql+psycopg://docusense:docusense_local_password@localhost:5432/docusense_test pytest tests/integration
"""
import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database.base import Base
from app.database.session import get_db
from app.models.user import Role
from app.main import app

TEST_DATABASE_URL = os.getenv(
    "DATABASE_URL_TEST",
    "postgresql+psycopg://docusense:docusense_local_password@localhost:5432/docusense_test",
)


@pytest.fixture(scope="session")
def engine():
    eng = create_engine(TEST_DATABASE_URL)
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)


@pytest.fixture()
def db_session(engine):
    TestingSessionLocal = sessionmaker(bind=engine)
    session = TestingSessionLocal()
    # Seed the default role each test needs — kept minimal on purpose;
    # full seed script is exercised separately in a seed-specific test.
    if not session.query(Role).filter_by(name="analyst").first():
        session.add(Role(name="analyst", description="test role"))
        session.commit()
    yield session
    session.rollback()
    session.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
