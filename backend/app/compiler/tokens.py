"""Token definitions for the SmartHome language."""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict


class TokenType(str, Enum):
    """All token categories emitted by the lexer."""

    # Device commands
    ENCENDER = "ENCENDER"
    APAGAR = "APAGAR"
    ACTIVAR = "ACTIVAR"
    DESACTIVAR = "DESACTIVAR"
    ABRIR = "ABRIR"
    CERRAR = "CERRAR"
    CONSULTAR = "CONSULTAR"

    # Other reserved words
    LISTAR = "LISTAR"
    DISPOSITIVOS = "DISPOSITIVOS"
    NOTIFICAR = "NOTIFICAR"
    ENVIAR = "ENVIAR"
    CORREO = "CORREO"
    A = "A"
    MENSAJE = "MENSAJE"
    SI = "SI"
    ENTONCES = "ENTONCES"

    IDENTIFIER = "IDENTIFIER"
    STRING = "STRING"
    NUMBER = "NUMBER"
    COMPARATOR = "COMPARATOR"
    NEWLINE = "NEWLINE"
    EOF = "EOF"


KEYWORDS = {
    token_type.value: token_type
    for token_type in TokenType
    if token_type
    not in {
        TokenType.IDENTIFIER,
        TokenType.STRING,
        TokenType.NUMBER,
        TokenType.COMPARATOR,
        TokenType.NEWLINE,
        TokenType.EOF,
    }
}

DEVICE_COMMANDS = {
    TokenType.ENCENDER,
    TokenType.APAGAR,
    TokenType.ACTIVAR,
    TokenType.DESACTIVAR,
    TokenType.ABRIR,
    TokenType.CERRAR,
    TokenType.CONSULTAR,
}


@dataclass(frozen=True)
class Token:
    """A source token, including its original lexeme and start position."""

    type: TokenType
    value: str
    line: int
    column: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.type.value,
            "value": self.value,
            "line": self.line,
            "column": self.column,
        }
