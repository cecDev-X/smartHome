"""SMTP e-mail adapter used by SmartHome (Mailpit by default)."""

import os
import smtplib
import ssl
from email.message import EmailMessage
from typing import Optional


class EmailSender:
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        sender: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        use_ssl: Optional[bool] = None,
        use_starttls: Optional[bool] = None,
    ):
        self.host = host or os.getenv("SMTP_HOST", "127.0.0.1")
        self.port = int(port if port is not None else os.getenv("SMTP_PORT", "1025"))
        self.sender = sender or os.getenv("SMTP_FROM", "smarthome@localhost")
        self.username = username if username is not None else os.getenv("SMTP_USER")
        self.password = password if password is not None else os.getenv("SMTP_PASSWORD")
        if use_ssl is None:
            use_ssl = os.getenv("SMTP_USE_SSL", "false").lower() in {"1", "true", "yes"}
        if use_starttls is None:
            use_starttls = os.getenv("SMTP_STARTTLS", "true").lower() in {"1", "true", "yes"}
        self.use_ssl = use_ssl
        self.use_starttls = use_starttls

    def send(self, recipient: str, message: str) -> None:
        email = EmailMessage()
        email["From"] = self.sender
        email["To"] = recipient
        email["Subject"] = "SmartHome"
        email.set_content(message)

        if self.use_ssl:
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(self.host, self.port, context=context, timeout=10) as server:
                if self.username and self.password:
                    server.login(self.username, self.password)
                server.send_message(email)
        else:
            with smtplib.SMTP(self.host, self.port, timeout=10) as server:
                if self.use_starttls:
                    server.starttls(context=ssl.create_default_context())
                if self.username and self.password:
                    server.login(self.username, self.password)
                server.send_message(email)
