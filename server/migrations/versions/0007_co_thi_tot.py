"""Các mục CÓ THÌ TỐT của đề: nhiệm vụ thưởng giờ, nhắc nghỉ mắt, tạm nghỉ hai giờ, xác thực hai bước (Q36 đến Q39)."""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = depends_on = None


def upgrade():
    op.add_column("messages", sa.Column("from_child", sa.Boolean, nullable=False, server_default="0"))  # nhắn hai chiều (Q35)
    op.add_column("children", sa.Column("pause_until", sa.String))
    op.add_column("policies", sa.Column("eye_break", sa.Boolean, nullable=False, server_default="1"))
    op.add_column("accounts", sa.Column("totp_secret", sa.LargeBinary))
    op.add_column("accounts", sa.Column("totp_step", sa.Integer))
    op.create_table("tasks", sa.Column("id", sa.Integer, primary_key=True), sa.Column("child_id", sa.Integer, sa.ForeignKey("children.id"), nullable=False),
                    sa.Column("text", sa.LargeBinary, nullable=False), sa.Column("minutes", sa.Integer, nullable=False), sa.Column("created_at", sa.String, nullable=False),
                    sa.Column("status", sa.String, nullable=False), sa.Column("done_at", sa.String), sa.Column("answered_at", sa.String), sqlite_autoincrement=True)
    op.create_index("ix_tasks_child_id", "tasks", ["child_id"])
