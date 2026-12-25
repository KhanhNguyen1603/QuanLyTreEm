"""Ảnh và giọng nói trong tin nhắn, ảnh con nộp khi làm xong nhiệm vụ (Q35, Q40)."""

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = depends_on = None


def upgrade():
    op.create_table("files", sa.Column("id", sa.Integer, primary_key=True), sa.Column("child_id", sa.Integer, sa.ForeignKey("children.id"), nullable=False),
                    sa.Column("message_id", sa.Integer, sa.ForeignKey("messages.id")), sa.Column("task_id", sa.Integer, sa.ForeignKey("tasks.id")),
                    sa.Column("kind", sa.String, nullable=False), sa.Column("mime", sa.String, nullable=False), sa.Column("data", sa.LargeBinary, nullable=False),
                    sa.Column("created_at", sa.String, nullable=False), sqlite_autoincrement=True)
    for cot in ("child_id", "message_id", "task_id"):
        op.create_index(f"ix_files_{cot}", "files", [cot])
