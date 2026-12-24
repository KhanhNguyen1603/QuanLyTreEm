"""Phiên 4: danh sách ứng dụng do máy của bé báo lên. Thêm tên tệp và lúc thấy lần đầu."""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = depends_on = None


def upgrade():
    op.add_column("policy_apps", sa.Column("exe", sa.String))
    op.add_column("policy_apps", sa.Column("added_at", sa.String))
