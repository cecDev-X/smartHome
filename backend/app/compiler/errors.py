"""Structured errors produced by the compiler front end."""

from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class CompilerError(Exception):
    category: str
    message: str
    line: int
    column: int
    code: str

    def __str__(self) -> str:
        return f"Error {self.category}, línea {self.line}, columna {self.column}: {self.message}"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "category": self.category,
            "code": self.code,
            "message": self.message,
            "line": self.line,
            "column": self.column,
        }


class LexicalError(CompilerError):
    def __init__(self, message: str, line: int, column: int, code: str = "LEXICAL_ERROR"):
        super().__init__("lexical", message, line, column, code)


class SyntaxCompilerError(CompilerError):
    def __init__(self, message: str, line: int, column: int, code: str = "SYNTAX_ERROR"):
        super().__init__("syntax", message, line, column, code)


class SemanticError(CompilerError):
    def __init__(self, message: str, line: int, column: int, code: str = "SEMANTIC_ERROR"):
        super().__init__("semantic", message, line, column, code)
