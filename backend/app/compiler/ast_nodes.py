"""Typed, JSON-serializable AST nodes for SmartHome."""

from dataclasses import dataclass
from typing import Any, Dict, List, Union


class AstNode:
    def to_dict(self) -> Dict[str, Any]:
        raise NotImplementedError


@dataclass(frozen=True)
class Identifier(AstNode):
    name: str

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "Identifier", "name": self.name}


@dataclass(frozen=True)
class Literal(AstNode):
    value: Union[str, int, float]
    value_type: str

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "Literal", "value": self.value, "valueType": self.value_type}


Expression = Union[Identifier, Literal]


@dataclass(frozen=True)
class Comparison(AstNode):
    left: Identifier
    operator: str
    right: Expression

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "Comparison",
            "left": self.left.to_dict(),
            "operator": self.operator,
            "right": self.right.to_dict(),
        }


@dataclass(frozen=True)
class DeviceCommand(AstNode):
    command: str
    target: str
    line: int = 1
    column: int = 1

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "DeviceCommand", "command": self.command, "target": self.target}


@dataclass(frozen=True)
class ListDevices(AstNode):
    line: int = 1
    column: int = 1

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "ListDevices"}


@dataclass(frozen=True)
class Notify(AstNode):
    message: str
    line: int = 1
    column: int = 1

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "Notify", "message": self.message}


@dataclass(frozen=True)
class SendEmail(AstNode):
    recipient: str
    message: str
    line: int = 1
    column: int = 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "SendEmail",
            "recipient": self.recipient,
            "message": self.message,
        }


ConditionalAction = Union[DeviceCommand, Notify]


@dataclass(frozen=True)
class Conditional(AstNode):
    condition: Comparison
    consequent: ConditionalAction
    line: int = 1
    column: int = 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "Conditional",
            "condition": self.condition.to_dict(),
            "consequent": self.consequent.to_dict(),
        }


Statement = Union[DeviceCommand, ListDevices, Notify, SendEmail, Conditional]


@dataclass(frozen=True)
class Program(AstNode):
    body: List[Statement]

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "Program", "body": [statement.to_dict() for statement in self.body]}
