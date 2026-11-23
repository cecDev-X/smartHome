"""Sequential, transaction-neutral interpreter for SmartHome IR."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from app.compiler.ir import IRInstruction, IROperation
from app.domain.devices import allowed_operations, state_label
from app.models.device import Device
from app.repositories.device_repository import DeviceRepository


def serialize_device(device: Device) -> Dict[str, Any]:
    return {
        "id": device.id,
        "identifier": device.identifier,
        "name": device.name,
        "device_type": device.device_type,
        "current_state": device.current_state,
        "state_label": state_label(device.device_type, device.current_state),
        "allowed_operations": sorted(allowed_operations(device.device_type)),
    }


@dataclass(frozen=True)
class ExecutionResult:
    command: str
    message: str
    device: Optional[str] = None
    previous_state: Optional[str] = None
    new_state: Optional[str] = None
    previous_state_code: Optional[str] = None
    new_state_code: Optional[str] = None
    devices: Optional[List[Dict[str, Any]]] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            key: value
            for key, value in {
                "command": self.command,
                "device": self.device,
                "previous_state": self.previous_state,
                "new_state": self.new_state,
                "previous_state_code": self.previous_state_code,
                "new_state_code": self.new_state_code,
                "message": self.message,
                "devices": self.devices,
            }.items()
            if value is not None
        }


class IRExecutor:
    """Execute validated IR without owning commit/rollback decisions."""

    def __init__(self, repository: DeviceRepository):
        self.repository = repository

    def execute(self, instructions: List[IRInstruction]) -> List[ExecutionResult]:
        results: List[ExecutionResult] = []
        for instruction in instructions:
            if instruction.operation == IROperation.HALT:
                break
            if instruction.operation == IROperation.SET_STATE:
                results.append(self._set_state(instruction))
            elif instruction.operation == IROperation.GET_STATE:
                results.append(self._get_state(instruction))
            elif instruction.operation == IROperation.LIST_DEVICES:
                devices = [serialize_device(device) for device in self.repository.list_all()]
                results.append(
                    ExecutionResult(
                        command="LISTAR DISPOSITIVOS",
                        message=f"Se encontraron {len(devices)} dispositivos.",
                        devices=devices,
                    )
                )
            else:
                raise RuntimeError(f"Operación IR no soportada: {instruction.operation.value}")
        return results

    def _require_device(self, identifier: Optional[str]) -> Device:
        if not identifier:
            raise RuntimeError("La instrucción IR no contiene dispositivo.")
        device = self.repository.get_by_identifier(identifier)
        if device is None:
            raise RuntimeError("El dispositivo validado dejó de existir durante la transacción.")
        return device

    def _set_state(self, instruction: IRInstruction) -> ExecutionResult:
        device = self._require_device(instruction.target)
        if instruction.value is None or instruction.source_command is None:
            raise RuntimeError("Instrucción SET_STATE incompleta.")
        previous_code = device.current_state
        previous_label = state_label(device.device_type, previous_code)
        self.repository.set_state(device, instruction.value)
        self.repository.add_execution_log(
            device.identifier,
            instruction.source_command,
            previous_code,
            instruction.value,
        )
        new_label = state_label(device.device_type, instruction.value)
        return ExecutionResult(
            command=instruction.source_command,
            device=device.identifier,
            previous_state=previous_label,
            new_state=new_label,
            previous_state_code=previous_code,
            new_state_code=instruction.value,
            message=f"{device.name} cambió de {previous_label} a {new_label} correctamente.",
        )

    def _get_state(self, instruction: IRInstruction) -> ExecutionResult:
        device = self._require_device(instruction.target)
        label = state_label(device.device_type, device.current_state)
        return ExecutionResult(
            command="CONSULTAR",
            device=device.identifier,
            new_state=label,
            new_state_code=device.current_state,
            message=f"El estado actual de {device.identifier} es {label}.",
        )
