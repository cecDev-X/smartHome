from dataclasses import dataclass

import pytest

from app.compiler.lexer import Lexer
from app.compiler.parser import Parser
from app.compiler.semantic import SemanticAnalyzer
from app.compiler.symbol_table import SymbolTable


@dataclass
class FakeDevice:
    identifier: str
    name: str
    device_type: str
    current_state: str


class FakeRepository:
    def __init__(self):
        self.devices = {
            "luz_sala": FakeDevice("luz_sala", "Luz de sala", "LUZ", "OFF"),
            "ventilador1": FakeDevice("ventilador1", "Ventilador", "VENTILADOR", "OFF"),
            "alarma1": FakeDevice("alarma1", "Alarma", "ALARMA", "INACTIVE"),
            "puerta_principal": FakeDevice("puerta_principal", "Puerta", "PUERTA", "CLOSED"),
        }

    def get_by_identifier(self, identifier):
        return self.devices.get(identifier)


def analyze(source):
    ast = Parser(Lexer(source).tokenize()).parse()
    return SemanticAnalyzer(SymbolTable(FakeRepository())).analyze(ast)


@pytest.mark.parametrize(
    "source",
    [
        "ENCENDER luz_sala",
        "APAGAR ventilador1",
        "ACTIVAR alarma1",
        "CERRAR puerta_principal",
        "CONSULTAR luz_sala",
        "LISTAR DISPOSITIVOS",
    ],
)
def test_valid_semantics(source):
    assert analyze(source) == []


@pytest.mark.parametrize(
    "source,code,fragment",
    [
        ("ENCENDER dispositivo99", "UNKNOWN_DEVICE", "no existe"),
        ("ENCENDER alarma1", "OPERATION_NOT_ALLOWED", "tipo ALARMA"),
        ("ACTIVAR luz_sala", "OPERATION_NOT_ALLOWED", "tipo LUZ"),
        ("ABRIR ventilador1", "OPERATION_NOT_ALLOWED", "tipo VENTILADOR"),
    ],
)
def test_invalid_semantics(source, code, fragment):
    errors = analyze(source)
    assert len(errors) == 1
    assert errors[0].category == "semantic"
    assert errors[0].code == code
    assert fragment in errors[0].message


def test_semantic_errors_keep_source_position_and_collect_multiple_errors():
    errors = analyze("ENCENDER luz_sala\nENCENDER inexistente\nACTIVAR luz_sala")

    assert [(error.code, error.line, error.column) for error in errors] == [
        ("UNKNOWN_DEVICE", 2, 1),
        ("OPERATION_NOT_ALLOWED", 3, 1),
    ]


@pytest.mark.parametrize(
    "source",
    [
        'NOTIFICAR "Hola"',
        'ENVIAR CORREO A "a@b.com" MENSAJE "Hola"',
        "SI temperatura > 30 ENTONCES ENCENDER ventilador1",
    ],
)
def test_sprint3_constructs_are_rejected_for_execution(source):
    error = analyze(source)[0]
    assert error.code == "EXECUTION_NOT_IMPLEMENTED"


def test_symbol_table_reflects_repository_state_without_a_second_state_store():
    repository = FakeRepository()
    symbols = SymbolTable(repository)
    assert symbols.resolve("luz_sala").current_state == "OFF"

    repository.devices["luz_sala"].current_state = "ON"
    assert symbols.resolve("luz_sala").current_state == "ON"
