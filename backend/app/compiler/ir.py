"""Serializable intermediate representation for SmartHome."""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Optional, Union


class IROperation(str, Enum):
    GET_STATE = "GET_STATE"
    SET_STATE = "SET_STATE"
    LIST_DEVICES = "LIST_DEVICES"
    COMPARE = "COMPARE"
    JUMP_IF_FALSE = "JUMP_IF_FALSE"
    NOTIFY = "NOTIFY"
    SEND_EMAIL = "SEND_EMAIL"
    HALT = "HALT"


@dataclass(frozen=True)
class IRInstruction:
    operation: IROperation
    target: Optional[str] = None
    value: Optional[Any] = None
    source_command: Optional[str] = None
    operator: Optional[str] = None
    left: Optional[str] = None
    right: Optional[Any] = None
    jump_to: Optional[int] = None
    recipient: Optional[str] = None
    message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {"operation": self.operation.value}
        if self.target is not None:
            result["target"] = self.target
        if self.value is not None:
            result["value"] = self.value
        if self.operator is not None:
            result["operator"] = self.operator
        if self.left is not None:
            result["left"] = self.left
        if self.right is not None:
            result["right"] = self.right
        if self.jump_to is not None:
            result["jump_to"] = self.jump_to
        if self.recipient is not None:
            result["recipient"] = self.recipient
        if self.message is not None:
            result["message"] = self.message
        return result
