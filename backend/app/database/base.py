from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Shared declarative base for all ORM models. Kept in its own module
    (rather than in session.py) so Alembic's env.py can import metadata
    without also importing the engine/session machinery.
    """
    pass
