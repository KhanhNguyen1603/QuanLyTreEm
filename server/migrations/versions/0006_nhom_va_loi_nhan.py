"""Q34: ba mẹ tự thêm, bỏ trang web trong từng nhóm. Q35: ba mẹ nhắn cho con."""

import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = depends_on = None


def upgrade():
    op.add_column("policies", sa.Column("web_groups", sa.JSON, nullable=False, server_default="{}"))
    op.create_table("messages", sa.Column("id", sa.Integer, primary_key=True), sa.Column("child_id", sa.Integer, sa.ForeignKey("children.id"), nullable=False),
                    sa.Column("text", sa.LargeBinary, nullable=False), sa.Column("sent_at", sa.String, nullable=False), sa.Column("shown_at", sa.String), sqlite_autoincrement=True)
    op.create_index("ix_messages_child_id", "messages", ["child_id"])
