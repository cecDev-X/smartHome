"""Repository-backed symbol table used during semantic analysis."""

from dataclasses import dataclass
from typing import Optional, Protocol

from app.domain.devices import allowed_operations


class DeviceRecord(Protocol):
    identifier: str
    name: str
    device_type: str
    current_state: str


class DeviceLookup(Protocol):
    def get_by_identifier(self, identifier: str) -> Optional[DeviceRecord]:
        ...


@dataclass(frozen=True)
class DeviceSymbol:
    identifier: str
    name: str
    device_type: str
    current_state: str
    operations: frozenset


class SymbolTable:
    """Resolve symbols from the persistent device repository.

    The table does not cache mutable state, keeping PostgreSQL as the only
    source of truth.
    """

    def __init__(self, repository: DeviceLookup):
        self.repository = repository

    def resolve(self, identifier: str) -> Optional[DeviceSymbol]:
        device = self.repository.get_by_identifier(identifier)
        if device is None:
            return None
        return DeviceSymbol(
            identifier=device.identifier,
            name=device.name,
            device_type=device.device_type,
            current_state=device.current_state,
            operations=allowed_operations(device.device_type),
        )

    def exists(self, identifier: str) -> bool:
        return self.resolve(identifier) is not None
