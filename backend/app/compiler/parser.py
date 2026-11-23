"""Recursive-descent parser for the SmartHome grammar."""

from typing import List, Union

from .ast_nodes import (
    Conditional,
    DeviceCommand,
    Identifier,
    ListDevices,
    Literal,
    Notify,
    Program,
    SendEmail,
)
from .errors import SyntaxCompilerError
from .tokens import DEVICE_COMMANDS, Token, TokenType


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.current = 0

    def parse(self) -> Program:
        body = []
        self._skip_newlines()

        if self._check(TokenType.EOF):
            token = self._peek()
            raise SyntaxCompilerError(
                "el programa debe contener al menos una instrucción.",
                token.line,
                token.column,
                "EMPTY_PROGRAM",
            )

        while not self._check(TokenType.EOF):
            body.append(self._parse_instruction())
            if not self._check(TokenType.NEWLINE) and not self._check(TokenType.EOF):
                token = self._peek()
                raise SyntaxCompilerError(
                    f"token sobrante {token.value!r}; cada instrucción debe terminar en su línea.",
                    token.line,
                    token.column,
                    "TRAILING_TOKEN",
                )
            self._skip_newlines()

        return Program(body)

    def _parse_instruction(self):
        token_type = self._peek().type
        if token_type in DEVICE_COMMANDS:
            return self._parse_device_command()
        if token_type == TokenType.LISTAR:
            return self._parse_list_devices()
        if token_type == TokenType.NOTIFICAR:
            return self._parse_notify()
        if token_type == TokenType.ENVIAR:
            return self._parse_send_email()
        if token_type == TokenType.SI:
            return self._parse_conditional()

        token = self._peek()
        if token.type == TokenType.IDENTIFIER:
            message = f"comando desconocido {token.value!r}."
            code = "UNKNOWN_COMMAND"
        else:
            message = f"se esperaba una instrucción, pero se encontró {token.value!r}."
            code = "EXPECTED_INSTRUCTION"
        raise SyntaxCompilerError(message, token.line, token.column, code)

    def _parse_device_command(self) -> DeviceCommand:
        command = self._advance()
        target = self._consume(
            TokenType.IDENTIFIER,
            "se esperaba un identificador de dispositivo.",
            "EXPECTED_DEVICE_IDENTIFIER",
        )
        return DeviceCommand(command.type.value, target.value, command.line, command.column)

    def _parse_list_devices(self) -> ListDevices:
        command = self._advance()
        self._consume(
            TokenType.DISPOSITIVOS,
            "se esperaba la palabra reservada DISPOSITIVOS después de LISTAR.",
            "EXPECTED_DISPOSITIVOS",
        )
        return ListDevices(command.line, command.column)

    def _parse_notify(self) -> Notify:
        command = self._advance()
        message = self._consume(
            TokenType.STRING,
            "se esperaba una cadena de texto después de NOTIFICAR.",
            "EXPECTED_MESSAGE_STRING",
        )
        return Notify(self._decode_string(message.value), command.line, command.column)

    def _parse_send_email(self) -> SendEmail:
        command = self._advance()
        self._consume(TokenType.CORREO, "se esperaba CORREO después de ENVIAR.", "EXPECTED_CORREO")
        self._consume(TokenType.A, "se esperaba A antes del destinatario.", "EXPECTED_A")
        recipient = self._consume(
            TokenType.STRING,
            "se esperaba el destinatario como cadena entre comillas.",
            "EXPECTED_RECIPIENT_STRING",
        )
        self._consume(
            TokenType.MENSAJE,
            "se esperaba MENSAJE después del destinatario.",
            "EXPECTED_MENSAJE",
        )
        message = self._consume(
            TokenType.STRING,
            "se esperaba el mensaje como cadena entre comillas.",
            "EXPECTED_MESSAGE_STRING",
        )
        return SendEmail(
            self._decode_string(recipient.value),
            self._decode_string(message.value),
            command.line,
            command.column,
        )

    def _parse_conditional(self) -> Conditional:
        command = self._advance()
        left = self._consume(
            TokenType.IDENTIFIER,
            "se esperaba un identificador después de SI.",
            "EXPECTED_CONDITION_IDENTIFIER",
        )
        operator = self._consume(
            TokenType.COMPARATOR,
            "se esperaba un operador de comparación (==, !=, >, <, >= o <=).",
            "EXPECTED_COMPARATOR",
        )
        right = self._parse_value()
        self._consume(
            TokenType.ENTONCES,
            "se esperaba la palabra reservada ENTONCES.",
            "EXPECTED_ENTONCES",
        )

        if self._peek().type in DEVICE_COMMANDS:
            consequent = self._parse_device_command()
        elif self._check(TokenType.NOTIFICAR):
            consequent = self._parse_notify()
        else:
            token = self._peek()
            raise SyntaxCompilerError(
                "se esperaba un comando de dispositivo o NOTIFICAR después de ENTONCES.",
                token.line,
                token.column,
                "EXPECTED_CONDITIONAL_ACTION",
            )

        from .ast_nodes import Comparison

        comparison = Comparison(Identifier(left.value), operator.value, right)
        return Conditional(comparison, consequent, command.line, command.column)

    def _parse_value(self) -> Union[Identifier, Literal]:
        token = self._peek()
        if token.type == TokenType.NUMBER:
            self._advance()
            value = float(token.value) if "." in token.value else int(token.value)
            return Literal(value, "number")
        if token.type == TokenType.STRING:
            self._advance()
            return Literal(self._decode_string(token.value), "string")
        if token.type == TokenType.IDENTIFIER:
            self._advance()
            return Identifier(token.value)
        raise SyntaxCompilerError(
            "se esperaba un número, identificador o cadena como valor de comparación.",
            token.line,
            token.column,
            "EXPECTED_COMPARISON_VALUE",
        )

    def _consume(self, token_type: TokenType, message: str, code: str) -> Token:
        if self._check(token_type):
            return self._advance()
        token = self._peek()
        raise SyntaxCompilerError(message, token.line, token.column, code)

    def _skip_newlines(self) -> None:
        while self._check(TokenType.NEWLINE):
            self._advance()

    def _check(self, token_type: TokenType) -> bool:
        return self._peek().type == token_type

    def _advance(self) -> Token:
        token = self._peek()
        if token.type != TokenType.EOF:
            self.current += 1
        return token

    def _peek(self) -> Token:
        return self.tokens[self.current]

    @staticmethod
    def _decode_string(lexeme: str) -> str:
        escapes = {"n": "\n", "r": "\r", "t": "\t", '"': '"', "\\": "\\"}
        content = lexeme[1:-1]
        result = []
        index = 0
        while index < len(content):
            if content[index] == "\\":
                index += 1
                result.append(escapes[content[index]])
            else:
                result.append(content[index])
            index += 1
        return "".join(result)
