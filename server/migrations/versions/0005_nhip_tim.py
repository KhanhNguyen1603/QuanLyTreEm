"""Mục 4.3 của đề: nhịp tim gửi trạng thái, số giây đã dùng và phiên bản luật máy đang áp."""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = depends_on = None


def upgrade():
    op.add_column("devices", sa.Column("state", sa.String))
    op.add_column("devices", sa.Column("used_sec", sa.Integer))
    op.add_column("devices", sa.Column("policy_version", sa.Integer))
