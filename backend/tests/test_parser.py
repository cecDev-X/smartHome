import pytest

from app.compiler.errors import SyntaxCompilerError
from app.compiler.lexer import Lexer
from app.compiler.parser import Parser


VALID_SOURCES = [
    "ENCENDER luz_sala",
    "APAGAR ventilador1",
    "ACTIVAR alarma1",
    "DESACTIVAR alarma1",
    "ABRIR puerta_principal",
    "CERRAR puerta_principal",
    "CONSULTAR luz_sala",
    "LISTAR DISPOSITIVOS",
    'NOTIFICAR "Prueba"',
    'ENVIAR CORREO A "a@b.com" MENSAJE "Hola"',
    "SI temperatura > 30 ENTONCES ENCENDER ventilador1",
    "ENCENDER alarma1",
    "ENCENDER dispositivo99",
]


def parse(source):
    return Parser(Lexer(source).tokenize()).parse()


@pytest.mark.parametrize("source", VALID_SOURCES)
def test_required_valid_programs(source):
    ast = parse(source)
    assert ast.to_dict()["type"] == "Program"
    assert len(ast.body) == 1


def test_device_command_ast_serialization():
    assert parse("ENCENDER luz_sala").to_dict() == {
        "type": "Program",
        "body": [
            {"type": "DeviceCommand", "command": "ENCENDER", "target": "luz_sala"}
        ],
    }


def test_conditional_ast_is_structured():
    result = parse("SI temperatura > 30 ENTONCES ENCENDER ventilador1").to_dict()
    conditional = result["body"][0]

    assert conditional == {
        "type": "Conditional",
        "condition": {
            "type": "Comparison",
            "left": {"type": "Identifier", "name": "temperatura"},
            "operator": ">",
            "right": {"type": "Literal", "value": 30, "valueType": "number"},
        },
        "consequent": {
            "type": "DeviceCommand",
            "command": "ENCENDER",
            "target": "ventilador1",
        },
    }


def test_multiple_instructions_blank_lines_and_trailing_newline():
    ast = parse("\nENCENDER luz_sala\n\nnotificar \"Lista\"\n")

    assert len(ast.body) == 2
    assert ast.to_dict()["body"][1] == {"type": "Notify", "message": "Lista"}


def test_original_identifier_case_is_preserved_and_command_is_normalized():
    node = parse("encender Luz_Sala").to_dict()["body"][0]

    assert node["command"] == "ENCENDER"
    assert node["target"] == "Luz_Sala"


def test_strings_are_safely_decoded_without_eval():
    node = parse('NOTIFICAR "línea\\n\u00fatil \\"ok\\""').to_dict()["body"][0]
    assert node["message"] == 'línea\nútil "ok"'


@pytest.mark.parametrize(
    "source,code",
    [
        ("ENCENDER", "EXPECTED_DEVICE_IDENTIFIER"),
        ("PRENDER luz_sala", "UNKNOWN_COMMAND"),
        ("SI temperatura > ENTONCES APAGAR ventilador1", "EXPECTED_COMPARISON_VALUE"),
        ("LISTAR", "EXPECTED_DISPOSITIVOS"),
        ('ENVIAR CORREO "a@b.com" MENSAJE "Hola"', "EXPECTED_A"),
        ("ENCENDER luz_sala extra", "TRAILING_TOKEN"),
        ("SI temperatura > 30 ENTONCES SI luz == ON ENTONCES APAGAR luz", "EXPECTED_CONDITIONAL_ACTION"),
    ],
)
def test_invalid_programs_report_specific_syntax_errors(source, code):
    with pytest.raises(SyntaxCompilerError) as error:
        parse(source)

    assert error.value.code == code
    assert error.value.line >= 1
    assert error.value.column >= 1


@pytest.mark.parametrize("source", ["", "   ", "\n\n"])
def test_empty_program_is_rejected(source):
    with pytest.raises(SyntaxCompilerError) as error:
        parse(source)

    assert error.value.code == "EMPTY_PROGRAM"
