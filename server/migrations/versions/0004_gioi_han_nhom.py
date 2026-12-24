"""Q29: giới hạn giờ riêng theo nhóm, và số giây từng nhóm giữ lại khi lịch sử bị xóa."""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = depends_on = None


def upgrade():
    op.add_column("policies", sa.Column("limits", sa.JSON, nullable=False, server_default="{}"))
    op.add_column("kept_usage", sa.Column("by_group", sa.JSON, nullable=False, server_default="{}"))
