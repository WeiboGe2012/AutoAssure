from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from .config import settings


class Base(DeclarativeBase):
    pass


engine = create_engine(settings.database_url, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    # Import models to ensure tables are registered
    from ..models.mock_rule import MockRule  # noqa: F401
    Base.metadata.create_all(bind=engine)


def get_session():
    return SessionLocal()