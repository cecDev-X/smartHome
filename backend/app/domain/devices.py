"""Canonical device types, states and compatibility rules."""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, FrozenSet, List


class DeviceType(str, Enum):
    LIGHT = "LUZ"
    FAN = "VENTILADOR"
    ALARM = "ALARMA"
    DOOR = "PUERTA"


class DeviceState(str, Enum):
    ON = "ON"
    OFF = "OFF"
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    OPEN = "OPEN"
    CLOSED = "CLOSED"


ALLOWED_OPERATIONS: Dict[str, FrozenSet[str]] = {
    DeviceType.LIGHT.value: frozenset({"ENCENDER", "APAGAR", "CONSULTAR"}),
    DeviceType.FAN.value: frozenset({"ENCENDER", "APAGAR", "CONSULTAR"}),
    DeviceType.ALARM.value: frozenset({"ACTIVAR", "DESACTIVAR", "CONSULTAR"}),
    DeviceType.DOOR.value: frozenset({"ABRIR", "CERRAR", "CONSULTAR"}),
}

COMMAND_STATES: Dict[str, str] = {
    "ENCENDER": DeviceState.ON.value,
    "APAGAR": DeviceState.OFF.value,
    "ACTIVAR": DeviceState.ACTIVE.value,
    "DESACTIVAR": DeviceState.INACTIVE.value,
    "ABRIR": DeviceState.OPEN.value,
    "CERRAR": DeviceState.CLOSED.value,
}

STATE_LABELS: Dict[str, Dict[str, str]] = {
    DeviceType.LIGHT.value: {"ON": "ENCENDIDA", "OFF": "APAGADA"},
    DeviceType.FAN.value: {"ON": "ENCENDIDO", "OFF": "APAGADO"},
    DeviceType.ALARM.value: {"ACTIVE": "ACTIVADA", "INACTIVE": "DESACTIVADA"},
    DeviceType.DOOR.value: {"OPEN": "ABIERTA", "CLOSED": "CERRADA"},
}


@dataclass(frozen=True)
class InitialDevice:
    identifier: str
    name: str
    device_type: str
    current_state: str


INITIAL_DEVICES: List[InitialDevice] = [
    InitialDevice("luz_sala", "Luz de sala", DeviceType.LIGHT.value, DeviceState.OFF.value),
    InitialDevice("ventilador1", "Ventilador", DeviceType.FAN.value, DeviceState.OFF.value),
    InitialDevice("alarma1", "Alarma", DeviceType.ALARM.value, DeviceState.INACTIVE.value),
    InitialDevice("puerta_principal", "Puerta principal", DeviceType.DOOR.value, DeviceState.CLOSED.value),
]


def allowed_operations(device_type: str) -> FrozenSet[str]:
    return ALLOWED_OPERATIONS.get(device_type, frozenset())


def state_label(device_type: str, state: str) -> str:
    return STATE_LABELS.get(device_type, {}).get(state, state)
