"""Environment-based PostgreSQL configuration."""

import os
from dataclasses import dataclass

from sqlalchemy import URL


@dataclass(frozen=True)
class DatabaseSettings:
    host: str
    port: int
    name: str
    user: str
    password: str
    echo: bool

    @property
    def sqlalchemy_url(self):
        explicit_url = os.getenv("DATABASE_URL")
        if explicit_url:
            return explicit_url
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.user,
            password=self.password or None,
            host=self.host,
            port=self.port,
            database=self.name,
        )


def get_database_settings() -> DatabaseSettings:
    return DatabaseSettings(
        host=os.getenv("DATABASE_HOST", "127.0.0.1"),
        port=int(os.getenv("DATABASE_PORT", "5432")),
        name=os.getenv("DATABASE_NAME", "smarthome"),
        user=os.getenv("DATABASE_USER", "smarthome"),
        password=os.getenv("DATABASE_PASSWORD", ""),
        echo=os.getenv("DATABASE_ECHO", "false").lower() in {"1", "true", "yes"},
    )
