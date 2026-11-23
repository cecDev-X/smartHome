"""Create devices and execution logs.

Revision ID: 20261123_01
Revises:
"""

from alembic import op
import sqlalchemy as sa

revision = "20261123_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "devices",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("identifier", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("device_type", sa.String(length=30), nullable=False),
        sa.Column("current_state", sa.String(length=30), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("device_type IN ('LUZ', 'VENTILADOR', 'ALARMA', 'PUERTA')", name="ck_device_type"),
        sa.CheckConstraint(
            "current_state IN ('ON', 'OFF', 'ACTIVE', 'INACTIVE', 'OPEN', 'CLOSED')",
            name="ck_device_state",
        ),
        sa.UniqueConstraint("identifier"),
    )
    op.create_index("ix_devices_identifier", "devices", ["identifier"], unique=True)
    op.create_table(
        "execution_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("device_identifier", sa.String(length=80), nullable=False),
        sa.Column("operation", sa.String(length=40), nullable=False),
        sa.Column("previous_state", sa.String(length=30), nullable=False),
        sa.Column("new_state", sa.String(length=30), nullable=False),
        sa.Column("executed_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["device_identifier"], ["devices.identifier"]),
    )
    op.create_index("ix_execution_logs_device_identifier", "execution_logs", ["device_identifier"])


def downgrade() -> None:
    op.drop_index("ix_execution_logs_device_identifier", table_name="execution_logs")
    op.drop_table("execution_logs")
    op.drop_index("ix_devices_identifier", table_name="devices")
    op.drop_table("devices")
