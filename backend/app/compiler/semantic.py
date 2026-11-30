"""Semantic validation for executable SmartHome programs."""

import re
from typing import List, Optional, Tuple

from .ast_nodes import (
    Comparison,
    Conditional,
    DeviceCommand,
    ListDevices,
    Literal,
    Notify,
    Program,
    SendEmail,
)
from .errors import SemanticError
from .symbol_table import SymbolTable

# Identifiers backed by simulated sensors rather than persisted devices.
SIMULATED_SENSORS = {"temperatura", "temperature"}

STATE_LABELS = {
    "ENCENDIDA",
    "APAGADA",
    "ENCENDIDO",
    "APAGADO",
    "ACTIVADA",
    "DESACTIVADA",
    "ABIERTA",
    "CERRADA",
    "ON",
    "OFF",
    "ACTIVE",
    "INACTIVE",
    "OPEN",
    "CLOSED",
}

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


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
            elif isinstance(statement, Notify):
                continue
            elif isinstance(statement, SendEmail):
                error = self._validate_send_email(statement)
                if error:
                    errors.append(error)
            elif isinstance(statement, Conditional):
                errors.extend(self._validate_conditional(statement))
        return errors

    def _validate_device_command(self, command: DeviceCommand):
        symbol = self.symbols.resolve(command.target)
        if symbol is None:
            # Allow commands against simulated sensors? Sensors are read-only.
            if command.target in SIMULATED_SENSORS:
                return SemanticError(
                    f"la operaci\u00f3n {command.command} no est\u00e1 permitida para el sensor {command.target}.",
                    command.line,
                    command.column,
                    "OPERATION_NOT_ALLOWED",
                )
            return SemanticError(
                f"el dispositivo '{command.target}' no existe.",
                command.line,
                command.column,
                "UNKNOWN_DEVICE",
            )
        if command.command not in symbol.operations:
            return SemanticError(
                f"la operaci\u00f3n {command.command} no est\u00e1 permitida para dispositivos de tipo {symbol.device_type}.",
                command.line,
                command.column,
                "OPERATION_NOT_ALLOWED",
            )
        return None

    def _validate_send_email(self, statement: SendEmail) -> Optional[SemanticError]:
        if not EMAIL_PATTERN.match(statement.recipient):
            return SemanticError(
                f"el destinatario '{statement.recipient}' no es un correo v\u00e1lido.",
                statement.line,
                statement.column,
                "INVALID_EMAIL",
            )
        return None

    def _validate_conditional(self, statement: Conditional) -> List[SemanticError]:
        errors: List[SemanticError] = []
        consequent = statement.consequent
        if isinstance(consequent, DeviceCommand):
            error = self._validate_device_command(consequent)
            if error:
                errors.append(error)
        elif isinstance(consequent, Notify):
            pass
        else:
            # SendEmail not allowed as conditional action per AST contract.
            pass

        condition_errors = self._validate_comparison(statement.condition, statement)
        errors.extend(condition_errors)
        return errors

    def _validate_comparison(self, comparison: Comparison, statement: Conditional) -> List[SemanticError]:
        errors: List[SemanticError] = []
        left_type = self._identifier_type(comparison.left.name)
        if left_type is None:
            if comparison.left.name in SIMULATED_SENSORS:
                left_type = "number"
            elif self.symbols.exists(comparison.left.name):
                left_type = "string"
            else:
                # Could be a state label used as left (unusual); reject.
                if comparison.left.name in STATE_LABELS:
                    left_type = "string"
                else:
                    errors.append(
                        SemanticError(
                            f"el identificador '{comparison.left.name}' no existe.",
                            statement.line,
                            statement.column,
                            "UNKNOWN_DEVICE",
                        )
                    )
                    return errors

        right_type = self._expression_type(comparison.right, statement)
        if right_type is None:
            # Unknown identifier on right.
            if isinstance(comparison.right, Literal):
                # Literal always typed; should not happen.
                pass
            else:
                identifier = comparison.right.name if hasattr(comparison.right, "name") else str(comparison.right)
                if identifier in SIMULATED_SENSORS:
                    right_type = "number"
                elif self.symbols.exists(identifier):
                    right_type = "string"
                elif identifier in STATE_LABELS:
                    right_type = "string"
                else:
                    errors.append(
                        SemanticError(
                            f"el identificador '{identifier}' no existe.",
                            statement.line,
                            statement.column,
                            "UNKNOWN_DEVICE",
                        )
                    )
                    return errors

        if left_type != right_type:
            errors.append(
                SemanticError(
                    "los tipos de la comparaci\u00f3n son incompatibles.",
                    statement.line,
                    statement.column,
                    "TYPE_MISMATCH",
                )
            )
            return errors

        if left_type == "number":
            if comparison.operator not in {"==", "!=", ">", "<", ">=", "<="}:
                errors.append(
                    SemanticError(
                        f"el operador '{comparison.operator}' no es v\u00e1lido para valores num\u00e9ricos.",
                        statement.line,
                        statement.column,
                        "INVALID_COMPARISON_OPERATOR",
                    )
                )
        else:
            if comparison.operator not in {"==", "!="}:
                errors.append(
                    SemanticError(
                        f"el operador '{comparison.operator}' no es v\u00e1lido para estados de texto.",
                        statement.line,
                        statement.column,
                        "INVALID_COMPARISON_OPERATOR",
                    )
                )
        return errors

    def _identifier_type(self, identifier: str) -> Optional[str]:
        if identifier in SIMULATED_SENSORS:
            return "number"
        if self.symbols.exists(identifier):
            return "string"
        if identifier in STATE_LABELS:
            return "string"
        return None

    def _expression_type(self, expression, statement) -> Optional[str]:
        if isinstance(expression, Literal):
            if isinstance(expression.value, bool):
                return "string"
            if isinstance(expression.value, (int, float)):
                return "number"
            return "string"
        # Identifier
        name = expression.name
        if name in SIMULATED_SENSORS:
            return "number"
        if self.symbols.exists(name):
            return "string"
        if name in STATE_LABELS:
            return "string"
        return None
