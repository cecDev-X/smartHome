import pytest

from app.compiler.ir import IROperation
from app.compiler.ir_generator import IRGenerator
from app.compiler.lexer import Lexer
from app.compiler.parser import Parser


def generate(source):
    ast = Parser(Lexer(source).tokenize()).parse()
    return IRGenerator().generate(ast)


@pytest.mark.parametrize(
    "source,operation,target,value",
    [
        ("ENCENDER luz_sala", "SET_STATE", "luz_sala", "ON"),
        ("APAGAR luz_sala", "SET_STATE", "luz_sala", "OFF"),
        ("ACTIVAR alarma1", "SET_STATE", "alarma1", "ACTIVE"),
        ("DESACTIVAR alarma1", "SET_STATE", "alarma1", "INACTIVE"),
        ("ABRIR puerta_principal", "SET_STATE", "puerta_principal", "OPEN"),
        ("CERRAR puerta_principal", "SET_STATE", "puerta_principal", "CLOSED"),
        ("CONSULTAR luz_sala", "GET_STATE", "luz_sala", None),
        ("LISTAR DISPOSITIVOS", "LIST_DEVICES", None, None),
    ],
)
def test_command_translation(source, operation, target, value):
    instruction = generate(source)[0]
    assert instruction.operation.value == operation
    assert instruction.target == target
    assert instruction.value == value


def test_ir_is_serializable_and_ends_in_halt():
    instructions = generate("ENCENDER luz_sala\nCONSULTAR luz_sala\nLISTAR DISPOSITIVOS")

    assert [item.operation for item in instructions] == [
        IROperation.SET_STATE,
        IROperation.GET_STATE,
        IROperation.LIST_DEVICES,
        IROperation.HALT,
    ]
    assert [item.to_dict() for item in instructions] == [
        {"operation": "SET_STATE", "target": "luz_sala", "value": "ON"},
        {"operation": "GET_STATE", "target": "luz_sala"},
        {"operation": "LIST_DEVICES"},
        {"operation": "HALT"},
    ]
