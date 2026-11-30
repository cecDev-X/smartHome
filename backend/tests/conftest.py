import os

import pytest
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import sessionmaker

# This is evaluated before test modules import app.main/app.database.session.
os.environ.setdefault("DATABASE_HOST", "127.0.0.1")
os.environ.setdefault("DATABASE_PORT", "5432")
os.environ.setdefault("DATABASE_NAME", "smarthome_test")
os.environ.setdefault("DATABASE_USER", "smarthome")
os.environ.setdefault("DATABASE_PASSWORD", "")

from app.database.base import Base
from app.database.config import get_database_settings
from app.domain.devices import INITIAL_DEVICES
from app.models.device import Device
from app.models.execution_log import ExecutionLog
from app.models.notification import Notification
from app.repositories.device_repository import seed_initial_devices


@pytest.fixture(scope="session")
def test_engine():
    settings = get_database_settings()
    if not settings.name.endswith("_test"):
        pytest.fail("Las pruebas de persistencia solo pueden ejecutarse en una base terminada en '_test'.")
    engine = create_engine(settings.sqlalchemy_url, pool_pre_ping=True)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    factory = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)
    with factory() as session:
        session.execute(delete(ExecutionLog))
        seed_initial_devices(session)
        for initial in INITIAL_DEVICES:
            device = session.query(Device).filter_by(identifier=initial.identifier).one()
            device.current_state = initial.current_state
        session.commit()
        yield session
        session.rollback()
