"""SMTP e-mail adapter used by SmartHome (Mailpit in development)."""

import os
import smtplib
from email.message import EmailMessage
from typing import Optional


class EmailSender:
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        sender: Optional[str] = None,
    ):
        self.host = host or os.getenv("SMTP_HOST", "127.0.0.1")
        self.port = int(port if port is not None else os.getenv("SMTP_PORT", "1025"))
        self.sender = sender or os.getenv("SMTP_FROM", "smarthome@localhost")

    def send(self, recipient: str, message: str) -> None:
        email = EmailMessage()
        email["From"] = self.sender
        email["To"] = recipient
        email["Subject"] = "SmartHome"
        email.set_content(message)

        with smtplib.SMTP(self.host, self.port, timeout=10) as server:
            server.send_message(email)
