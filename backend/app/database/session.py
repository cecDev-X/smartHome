"""Engine, sessions and non-destructive schema initialization."""

from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database.base import Base
from app.database.config import get_database_settings
from app.repositories.device_repository import seed_initial_devices

settings = get_database_settings()
engine = create_engine(settings.sqlalchemy_url, echo=settings.echo, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def initialize_database() -> None:
    # Import models before create_all so their metadata is registered.
    import app.models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        try:
            seed_initial_devices(session)
            session.commit()
        except Exception:
            session.rollback()
            raise


def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
