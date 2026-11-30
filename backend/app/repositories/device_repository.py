"""All SQL access for devices and execution logs."""

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.devices import INITIAL_DEVICES
from app.models.device import Device
from app.models.execution_log import ExecutionLog
from app.models.notification import Notification


class DeviceRepository:
    def __init__(self, session: Session):
        self.session = session

    def list_all(self) -> List[Device]:
        return list(self.session.scalars(select(Device).order_by(Device.id)).all())

    def get_by_identifier(self, identifier: str) -> Optional[Device]:
        return self.session.scalar(select(Device).where(Device.identifier == identifier))

    def set_state(self, device: Device, new_state: str) -> Device:
        device.current_state = new_state
        self.session.flush()
        return device

    def add_execution_log(
        self,
        device_identifier: str,
        operation: str,
        previous_state: str,
        new_state: str,
    ) -> ExecutionLog:
        entry = ExecutionLog(
            device_identifier=device_identifier,
            operation=operation,
            previous_state=previous_state,
            new_state=new_state,
        )
        self.session.add(entry)
        self.session.flush()
        return entry


class NotificationRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, message: str) -> Notification:
        notification = Notification(message=message)
        self.session.add(notification)
        self.session.flush()
        return notification

    def list_all(self) -> List[Notification]:
        return list(self.session.scalars(select(Notification).order_by(Notification.id)).all())


def seed_initial_devices(session: Session) -> None:
    """Insert missing built-in devices without changing existing records."""
    repository = DeviceRepository(session)
    for initial in INITIAL_DEVICES:
        if repository.get_by_identifier(initial.identifier) is None:
            session.add(
                Device(
                    identifier=initial.identifier,
                    name=initial.name,
                    device_type=initial.device_type,
                    current_state=initial.current_state,
                )
            )
    session.flush()
