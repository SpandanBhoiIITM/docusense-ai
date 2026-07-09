from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.config.settings import settings

# pool_pre_ping avoids "server closed the connection unexpectedly" errors that
# happen when a managed Postgres (Neon) drops idle connections — very common
# on serverless/free-tier Postgres, and a classic source of intermittent 500s.
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    echo=settings.DEBUG,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """
    FastAPI dependency. Yields a session and guarantees it's closed even if
    the request raises — using `with` here would be equally valid, but the
    explicit try/finally is clearer for interns reading this for the first time.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
