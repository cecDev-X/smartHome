"""Sequential, transaction-neutral interpreter for SmartHome IR."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from app.compiler.ir import IRInstruction, IROperation
from app.domain.devices import allowed_operations, state_label
from app.models.device import Device
from app.models.notification import Notification
from app.repositories.device_repository import DeviceRepository, NotificationRepository
from app.services.email import EmailSender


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

    # Simulated temperature sensor value for conditional evaluation.
    SIMULATED_TEMPERATURE = 32.0

    def __init__(self, repository: DeviceRepository, email_sender=None):
        self.repository = repository
        self.email_sender = email_sender if email_sender is not None else EmailSender()
        self._condition: bool = False
        self.pending_emails: list = []

    def execute(self, instructions: List[IRInstruction]) -> List[ExecutionResult]:
        results: List[ExecutionResult] = []
        pc = 0
        total = len(instructions)
        while pc < total:
            instruction = instructions[pc]
            if instruction.operation == IROperation.HALT:
                break
            if instruction.operation == IROperation.SET_STATE:
                results.append(self._set_state(instruction))
                pc += 1
            elif instruction.operation == IROperation.GET_STATE:
                results.append(self._get_state(instruction))
                pc += 1
            elif instruction.operation == IROperation.LIST_DEVICES:
                devices = [serialize_device(device) for device in self.repository.list_all()]
                results.append(
                    ExecutionResult(
                        command="LISTAR DISPOSITIVOS",
                        message=f"Se encontraron {len(devices)} dispositivos.",
                        devices=devices,
                    )
                )
                pc += 1
            elif instruction.operation == IROperation.COMPARE:
                self._condition = self._evaluate_condition(instruction)
                pc += 1
            elif instruction.operation == IROperation.JUMP_IF_FALSE:
                if not self._condition:
                    pc = instruction.jump_to if instruction.jump_to is not None else total
                else:
                    pc += 1
            elif instruction.operation == IROperation.NOTIFY:
                results.append(self._notify(instruction))
                pc += 1
            elif instruction.operation == IROperation.SEND_EMAIL:
                results.append(self._send_email(instruction))
                pc += 1
            else:
                raise RuntimeError(f"Operaci\u00f3n IR no soportada: {instruction.operation.value}")
        return results

    def _require_device(self, identifier: Optional[str]) -> Device:
        if not identifier:
            raise RuntimeError("La instrucci\u00f3n IR no contiene dispositivo.")
        device = self.repository.get_by_identifier(identifier)
        if device is None:
            raise RuntimeError("El dispositivo validado dej\u00f3 de existir durante la transacci\u00f3n.")
        return device

    def _set_state(self, instruction: IRInstruction) -> ExecutionResult:
        device = self._require_device(instruction.target)
        if instruction.value is None or instruction.source_command is None:
            raise RuntimeError("Instrucci\u00f3n SET_STATE incompleta.")
        previous_code = device.current_state
        previous_label = state_label(device.device_type, previous_code)
        self.repository.set_state(device, str(instruction.value))
        self.repository.add_execution_log(
            device.identifier,
            instruction.source_command,
            previous_code,
            str(instruction.value),
        )
        new_label = state_label(device.device_type, str(instruction.value))
        return ExecutionResult(
            command=instruction.source_command,
            device=device.identifier,
            previous_state=previous_label,
            new_state=new_label,
            previous_state_code=previous_code,
            new_state_code=str(instruction.value),
            message=f"{device.name} cambi\u00f3 de {previous_label} a {new_label} correctamente.",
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

    def _notify(self, instruction: IRInstruction) -> ExecutionResult:
        message = instruction.message or instruction.value
        if message is None:
            raise RuntimeError("Instrucci\u00f3n NOTIFY incompleta.")
        message = str(message)
        NotificationRepository(self.repository.session).add(message)
        return ExecutionResult(
            command="NOTIFICAR",
            message=f"Notificaci\u00f3n registrada: {message}.",
        )

    def _send_email(self, instruction: IRInstruction) -> ExecutionResult:
        recipient = instruction.recipient or instruction.target
        message = instruction.message or instruction.value
        if not recipient or message is None:
            raise RuntimeError("Instrucci\u00f3n SEND_EMAIL incompleta.")
        recipient = str(recipient)
        message = str(message)
        # SMTP is an external, non-transactional effect: queue it and send it
        # only after the SQL transaction has been committed successfully.
        self.pending_emails.append((recipient, message))
        return ExecutionResult(
            command="ENVIAR CORREO",
            message=f"Correo encolado para envio a {recipient}.",
            device=recipient,
        )

    def send_pending_emails(self) -> None:
        for recipient, message in self.pending_emails:
            self.email_sender.send(recipient, message)
        self.pending_emails.clear()

    def _evaluate_condition(self, instruction: IRInstruction) -> bool:
        left_value = self._resolve_condition_operand(instruction.left or instruction.target)
        right_value = self._resolve_condition_operand(instruction.right if instruction.right is not None else instruction.value)
        operator = instruction.operator or "=="
        # Type coercion: numbers compare numerically, strings lexically/state.
        if isinstance(left_value, (int, float)) and isinstance(right_value, (int, float)):
            l = left_value
            r = right_value
        else:
            l = str(left_value)
            r = str(right_value)
        if operator == "==":
            return l == r
        if operator == "!=":
            return l != r
        if operator == ">":
            return l > r
        if operator == "<":
            return l < r
        if operator == ">=":
            return l >= r
        if operator == "<=":
            return l <= r
        raise RuntimeError(f"Operador de comparaci\u00f3n no soportado: {operator}")

    def _resolve_condition_operand(self, operand: Any) -> Any:
        if operand is None:
            return None
        if isinstance(operand, bool):
            return operand
        if isinstance(operand, (int, float)):
            return operand
        text = str(operand)
        # Simulated temperature sensor.
        if text in {"temperatura", "temperature"}:
            return self.SIMULATED_TEMPERATURE
        # Numeric literal passed as string.
        try:
            if "." in text:
                return float(text)
            return int(text)
        except ValueError:
            pass
        # Device state.
        device = self.repository.get_by_identifier(text)
        if device is not None:
            from app.domain.devices import state_label

            return state_label(device.device_type, device.current_state)
        # State label or raw value.
        return text
