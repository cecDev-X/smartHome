import pytest
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.compiler.ir_generator import IRGenerator
from app.compiler.lexer import Lexer
from app.compiler.parser import Parser
from app.execution.executor import IRExecutor
from app.models.device import Device
from app.models.execution_log import ExecutionLog
from app.repositories.device_repository import DeviceRepository


def instructions(source):
    return IRGenerator().generate(Parser(Lexer(source).tokenize()).parse())


def run(source, session):
    return IRExecutor(DeviceRepository(session)).execute(instructions(source))


@pytest.mark.parametrize(
    "source,identifier,expected",
    [
        ("ENCENDER luz_sala", "luz_sala", "ON"),
        ("APAGAR luz_sala", "luz_sala", "OFF"),
        ("ACTIVAR alarma1", "alarma1", "ACTIVE"),
        ("DESACTIVAR alarma1", "alarma1", "INACTIVE"),
        ("ABRIR puerta_principal", "puerta_principal", "OPEN"),
        ("CERRAR puerta_principal", "puerta_principal", "CLOSED"),
    ],
)
def test_state_changes(source, identifier, expected, db_session):
    run(source, db_session)
    assert DeviceRepository(db_session).get_by_identifier(identifier).current_state == expected


def test_query_observes_previous_change_in_same_transaction(db_session):
    results = run("ENCENDER luz_sala\nCONSULTAR luz_sala", db_session)

    assert results[0].new_state == "ENCENDIDA"
    assert results[1].new_state == "ENCENDIDA"
    assert results[1].new_state_code == "ON"


def test_list_returns_registered_devices(db_session):
    result = run("LISTAR DISPOSITIVOS", db_session)[0]
    assert len(result.devices) == 4
    assert {device["identifier"] for device in result.devices} == {
        "luz_sala",
        "ventilador1",
        "alarma1",
        "puerta_principal",
    }


def test_idempotent_command_keeps_correct_state_and_logs_success(db_session):
    run("ENCENDER luz_sala\nENCENDER luz_sala", db_session)
    device = DeviceRepository(db_session).get_by_identifier("luz_sala")
    logs = list(db_session.scalars(select(ExecutionLog)).all())

    assert device.current_state == "ON"
    assert len(logs) == 2
    assert logs[-1].previous_state == logs[-1].new_state == "ON"


def test_state_persists_in_a_new_database_session(db_session, test_engine):
    run("ENCENDER luz_sala", db_session)
    db_session.commit()

    factory = sessionmaker(bind=test_engine)
    with factory() as new_session:
        persisted = DeviceRepository(new_session).get_by_identifier("luz_sala")
        assert persisted.current_state == "ON"


class FailingRepository(DeviceRepository):
    def __init__(self, session):
        super().__init__(session)
        self.updates = 0

    def set_state(self, device, new_state):
        self.updates += 1
        if self.updates == 2:
            raise RuntimeError("fallo simulado")
        return super().set_state(device, new_state)


def test_rollback_after_persistence_failure_reverts_first_update(db_session, test_engine):
    executor = IRExecutor(FailingRepository(db_session))
    with pytest.raises(RuntimeError, match="fallo simulado"):
        executor.execute(instructions("ENCENDER luz_sala\nACTIVAR alarma1"))
    db_session.rollback()

    factory = sessionmaker(bind=test_engine)
    with factory() as verification:
        assert DeviceRepository(verification).get_by_identifier("luz_sala").current_state == "OFF"
        assert DeviceRepository(verification).get_by_identifier("alarma1").current_state == "INACTIVE"
        assert verification.scalar(select(ExecutionLog).limit(1)) is None
