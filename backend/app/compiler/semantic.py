"""Semantic validation for executable SmartHome programs."""

from typing import List

from .ast_nodes import Conditional, DeviceCommand, ListDevices, Notify, Program, SendEmail
from .errors import SemanticError
from .symbol_table import SymbolTable


class SemanticAnalyzer:
    def __init__(self, symbols: SymbolTable):
        self.symbols = symbols

    def analyze(self, program: Program) -> List[SemanticError]:
        errors: List[SemanticError] = []
        for statement in program.body:
            if isinstance(statement, DeviceCommand):
                error = self._validate_device_command(statement)
                if error:
                    errors.append(error)
            elif isinstance(statement, ListDevices):
                continue
            elif isinstance(statement, (Notify, SendEmail, Conditional)):
                errors.append(
                    SemanticError(
                        f"la ejecución de {statement.__class__.__name__} estará disponible en el Sprint 3.",
                        statement.line,
                        statement.column,
                        "EXECUTION_NOT_IMPLEMENTED",
                    )
                )
        return errors

    def _validate_device_command(self, command: DeviceCommand):
        symbol = self.symbols.resolve(command.target)
        if symbol is None:
            return SemanticError(
                f"el dispositivo '{command.target}' no existe.",
                command.line,
                command.column,
                "UNKNOWN_DEVICE",
            )
        if command.command not in symbol.operations:
            return SemanticError(
                f"la operación {command.command} no está permitida para dispositivos de tipo {symbol.device_type}.",
                command.line,
                command.column,
                "OPERATION_NOT_ALLOWED",
            )
        return None
