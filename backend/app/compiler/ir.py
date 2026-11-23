"""Serializable intermediate representation for SmartHome."""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Optional


class IROperation(str, Enum):
    GET_STATE = "GET_STATE"
    SET_STATE = "SET_STATE"
    LIST_DEVICES = "LIST_DEVICES"
    HALT = "HALT"
    # Reserved for Sprint 3: COMPARE, JUMP_IF_FALSE, NOTIFY, SEND_EMAIL.


@dataclass(frozen=True)
class IRInstruction:
    operation: IROperation
    target: Optional[str] = None
    value: Optional[str] = None
    source_command: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        result: Dict[str, Any] = {"operation": self.operation.value}
        if self.target is not None:
            result["target"] = self.target
        if self.value is not None:
            result["value"] = self.value
        return result
