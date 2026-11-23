import pytest

from app.compiler.errors import LexicalError
from app.compiler.lexer import Lexer
from app.compiler.tokens import TokenType


def test_tokenizes_device_command_with_positions():
    tokens = Lexer("ENCENDER luz_sala").tokenize()

    assert [(token.type, token.value, token.line, token.column) for token in tokens] == [
        (TokenType.ENCENDER, "ENCENDER", 1, 1),
        (TokenType.IDENTIFIER, "luz_sala", 1, 10),
        (TokenType.EOF, "", 1, 18),
    ]


def test_keywords_are_case_insensitive_and_identifiers_preserve_case():
    tokens = Lexer("eNcEnDeR Luz_Sala").tokenize()

    assert tokens[0].type == TokenType.ENCENDER
    assert tokens[0].value == "eNcEnDeR"
    assert tokens[1].type == TokenType.IDENTIFIER
    assert tokens[1].value == "Luz_Sala"


def test_tokenizes_numbers_comparators_strings_and_newlines():
    source = 'SI temperatura >= 30.5 ENTONCES NOTIFICAR "Hace \\"calor\\""\n\nLISTAR DISPOSITIVOS'
    tokens = Lexer(source).tokenize()

    assert [token.type for token in tokens] == [
        TokenType.SI,
        TokenType.IDENTIFIER,
        TokenType.COMPARATOR,
        TokenType.NUMBER,
        TokenType.ENTONCES,
        TokenType.NOTIFICAR,
        TokenType.STRING,
        TokenType.NEWLINE,
        TokenType.NEWLINE,
        TokenType.LISTAR,
        TokenType.DISPOSITIVOS,
        TokenType.EOF,
    ]
    assert tokens[2].value == ">="
    assert tokens[3].value == "30.5"
    assert tokens[8].line == 2
    assert tokens[9].line == 3


@pytest.mark.parametrize("operator", ["==", "!=", ">", "<", ">=", "<="])
def test_all_comparators(operator):
    tokens = Lexer(f"SI valor {operator} 1 ENTONCES NOTIFICAR \"ok\"").tokenize()
    comparator = next(token for token in tokens if token.type == TokenType.COMPARATOR)
    assert comparator.value == operator


def test_unknown_character_reports_exact_position():
    lexer = Lexer("ENCENDER luz@")

    with pytest.raises(LexicalError) as error:
        lexer.tokenize()

    assert error.value.code == "UNKNOWN_CHARACTER"
    assert error.value.line == 1
    assert error.value.column == 13
    assert "'@'" in error.value.message


def test_unclosed_string_is_lexical_error():
    with pytest.raises(LexicalError) as error:
        Lexer('NOTIFICAR "Mensaje incompleto').tokenize()

    assert error.value.code == "UNCLOSED_STRING"
    assert (error.value.line, error.value.column) == (1, 11)


def test_invalid_escape_is_lexical_error():
    with pytest.raises(LexicalError) as error:
        Lexer('NOTIFICAR "ruta\\q"').tokenize()

    assert error.value.code == "INVALID_ESCAPE"
    assert error.value.column == 16


def test_windows_newline_counts_as_one_newline():
    tokens = Lexer("LISTAR DISPOSITIVOS\r\nAPAGAR luz").tokenize()

    assert tokens[2].type == TokenType.NEWLINE
    assert tokens[2].value == "\r\n"
    assert tokens[3].line == 2
    assert tokens[3].column == 1
