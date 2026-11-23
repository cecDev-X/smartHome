"""Hand-written lexer for SmartHome source programs."""

from typing import List

from .errors import LexicalError
from .tokens import KEYWORDS, Token, TokenType


class Lexer:
    """Convert SmartHome source text into positioned tokens."""

    VALID_ESCAPES = {"\"", "\\", "n", "r", "t"}

    def __init__(self, source: str):
        self.source = source
        self.tokens: List[Token] = []
        self.index = 0
        self.line = 1
        self.column = 1

    def tokenize(self) -> List[Token]:
        while not self._at_end():
            char = self._current()

            if char in " \t\f\v":
                self._advance()
            elif char in "\r\n":
                self._scan_newline()
            elif self._is_ascii_letter(char) or char == "_":
                self._scan_identifier()
            elif char.isascii() and char.isdigit():
                self._scan_number()
            elif char == '"':
                self._scan_string()
            elif char in "=!><":
                self._scan_comparator()
            else:
                raise LexicalError(
                    f"carácter {char!r} no reconocido.",
                    self.line,
                    self.column,
                    "UNKNOWN_CHARACTER",
                )

        self.tokens.append(Token(TokenType.EOF, "", self.line, self.column))
        return self.tokens

    def _scan_newline(self) -> None:
        start_line, start_column = self.line, self.column
        if self._current() == "\r" and self._peek() == "\n":
            value = "\r\n"
            self.index += 2
        else:
            value = self._current()
            self.index += 1
        self.tokens.append(Token(TokenType.NEWLINE, value, start_line, start_column))
        self.line += 1
        self.column = 1

    def _scan_identifier(self) -> None:
        start = self.index
        line, column = self.line, self.column
        while not self._at_end():
            char = self._current()
            if not (self._is_ascii_letter(char) or (char.isascii() and char.isdigit()) or char == "_"):
                break
            self._advance()

        value = self.source[start:self.index]
        token_type = KEYWORDS.get(value.upper(), TokenType.IDENTIFIER)
        self.tokens.append(Token(token_type, value, line, column))

    def _scan_number(self) -> None:
        start = self.index
        line, column = self.line, self.column
        while not self._at_end() and self._current().isascii() and self._current().isdigit():
            self._advance()

        if (
            not self._at_end()
            and self._current() == "."
            and self._peek().isascii()
            and self._peek().isdigit()
        ):
            self._advance()
            while not self._at_end() and self._current().isascii() and self._current().isdigit():
                self._advance()

        self.tokens.append(Token(TokenType.NUMBER, self.source[start:self.index], line, column))

    def _scan_string(self) -> None:
        start = self.index
        start_line, start_column = self.line, self.column
        self._advance()  # opening quote

        while not self._at_end():
            char = self._current()
            if char == '"':
                self._advance()
                self.tokens.append(
                    Token(TokenType.STRING, self.source[start:self.index], start_line, start_column)
                )
                return
            if char in "\r\n":
                raise LexicalError(
                    "cadena sin cerrar antes del fin de línea.",
                    start_line,
                    start_column,
                    "UNCLOSED_STRING",
                )
            if char == "\\":
                escape_line, escape_column = self.line, self.column
                next_char = self._peek()
                if not next_char or next_char not in self.VALID_ESCAPES:
                    sequence = "\\" + next_char if next_char else "\\"
                    raise LexicalError(
                        f"secuencia de escape {sequence!r} inválida.",
                        escape_line,
                        escape_column,
                        "INVALID_ESCAPE",
                    )
                self._advance()
                self._advance()
                continue
            self._advance()

        raise LexicalError(
            "cadena sin cerrar al final del archivo.",
            start_line,
            start_column,
            "UNCLOSED_STRING",
        )

    def _scan_comparator(self) -> None:
        line, column = self.line, self.column
        first = self._current()
        second = self._peek()

        if first in "<>" and second == "=":
            value = first + second
            self._advance()
            self._advance()
        elif first in "<>":
            value = first
            self._advance()
        elif first in "=!" and second == "=":
            value = first + second
            self._advance()
            self._advance()
        else:
            raise LexicalError(
                f"operador iniciado por {first!r} no reconocido; use '==' o '!='.",
                line,
                column,
                "INVALID_OPERATOR",
            )

        self.tokens.append(Token(TokenType.COMPARATOR, value, line, column))

    def _advance(self) -> str:
        char = self.source[self.index]
        self.index += 1
        self.column += 1
        return char

    def _current(self) -> str:
        return self.source[self.index]

    def _peek(self) -> str:
        next_index = self.index + 1
        return self.source[next_index] if next_index < len(self.source) else ""

    def _at_end(self) -> bool:
        return self.index >= len(self.source)

    @staticmethod
    def _is_ascii_letter(char: str) -> bool:
        return char.isascii() and char.isalpha()
