"""Phiên 5: vân tay của máy, và khóa chống trùng của các lô sự kiện đã nhận."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = depends_on = None


def upgrade():
    op.add_column("devices", sa.Column("fingerprint", sa.String))
    op.create_table("batches", sa.Column("device_id", sa.Integer, sa.ForeignKey("devices.id"), primary_key=True),
                    sa.Column("key", sa.String, primary_key=True, nullable=False), sa.Column("at", sa.String, nullable=False))
