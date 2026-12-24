"""Bảng ban đầu. Cột LargeBinary là cột được mã hóa AES-GCM."""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = depends_on = None


def _chu(ten, trong=False, **kem):
    return sa.Column(ten, sa.String, nullable=trong, **kem)


def _so(ten, trong=False):
    return sa.Column(ten, sa.Integer, nullable=trong)


def _kin(ten):
    return sa.Column(ten, sa.LargeBinary, nullable=False)


def _toi(ten, bang, trong=False, **kem):
    return sa.Column(ten, sa.Integer, sa.ForeignKey(f"{bang}.id"), nullable=trong, **kem)


def _id():
    return sa.Column("id", sa.Integer, primary_key=True)


def upgrade():
    op.create_table("accounts", _id(), _chu("role"), _kin("email"), _chu("email_hash", unique=True), _kin("name"), _chu("status"),
                    _chu("created_at"), _chu("password_hash"), _chu("recovery_hash", True))
    op.create_table("children", _id(), _toi("parent_id", "accounts"), _toi("account_id", "accounts", unique=True), _kin("name"),
                    _so("age"), _chu("avatar"), _chu("data_deleted_at", True))
    op.create_index("ix_children_parent_id", "children", ["parent_id"])
    op.create_table("devices", _id(), _toi("child_id", "children"), _kin("name"), _kin("windows_user"), _chu("secret_hash"),
                    _chu("last_seen"), sa.Column("locked_by_parent", sa.Boolean, nullable=False), _chu("revoked_at", True))
    op.create_index("ix_devices_child_id", "devices", ["child_id"])
    op.create_table("policies", _id(), _toi("child_id", "children", unique=True), _so("version"), _chu("timezone"),
                    _so("quota_weekday"), _so("quota_weekend"), sa.Column("schedule", sa.JSON, nullable=False),
                    sa.Column("categories", sa.JSON, nullable=False))
    op.create_table("policy_apps", _toi("policy_id", "policies", primary_key=True), _chu("sha256", primary_key=True), _chu("name"),
                    _chu("category"), _chu("action"))
    op.create_table("policy_domains", _toi("policy_id", "policies", primary_key=True), _chu("domain", primary_key=True), _chu("action"))
    op.create_table("events", _chu("ts"), _toi("device_id", "devices"), _toi("child_id", "children"), _chu("type"), _kin("subject"),
                    _so("duration_sec"), _toi("policy_id", "policies"))
    op.create_index("ix_events_child_ts", "events", ["child_id", "ts"])
    op.create_index("ix_events_ts", "events", ["ts"])
    op.create_table("kept_usage", _toi("child_id", "children", primary_key=True), _chu("day"), _so("used_sec"), _so("granted_sec"))
    op.create_table("requests", _id(), _toi("child_id", "children"), _toi("device_id", "devices", True), _chu("kind"),
                    _so("minutes", True), _kin("subject"), _kin("reason"), _chu("created_at"), _chu("status"),
                    _so("granted_minutes", True), _kin("reply"), _chu("answered_at", True), _toi("answered_by", "accounts", True),
                    sqlite_autoincrement=True)
    op.create_index("ix_requests_child_id", "requests", ["child_id"])
    op.create_table("enrollments", _toi("child_id", "children", primary_key=True), _chu("code_hash", unique=True), _chu("expires_at"))
    op.create_table("sessions", _chu("token_hash", primary_key=True), _toi("account_id", "accounts"), _chu("expires_at"))
    op.create_index("ix_sessions_account_id", "sessions", ["account_id"])
    op.create_table("login_attempts", _chu("email_hash", primary_key=True), _so("fails"), _chu("last_at"), _chu("locked_until", True))
    op.create_table("audit", _id(), _chu("ts"), _toi("actor_id", "accounts", True), _toi("device_id", "devices", True), _chu("ip"),
                    _toi("child_id", "children", True), _chu("field"), _kin("old"), _kin("new"))
    op.create_index("ix_audit_ts", "audit", ["ts"])
    op.create_index("ix_audit_child_id", "audit", ["child_id"])
    op.create_table("admin_log", _id(), _chu("ts"), _toi("actor_id", "accounts"), _chu("ip"), _toi("account_id", "accounts"),
                    _chu("action"))
    op.create_table("settings", _chu("name", primary_key=True), _kin("value"))


def downgrade():
    for ten in ("settings", "admin_log", "audit", "login_attempts", "sessions", "enrollments", "requests", "kept_usage", "events",
                "policy_domains", "policy_apps", "policies", "devices", "children", "accounts"):
        op.drop_table(ten)
