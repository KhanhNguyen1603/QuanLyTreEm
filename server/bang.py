"""Các bảng của database. Đổi bảng ở đây thì phải thêm một tệp trong migrations/versions/, có test so hai bên.

Một phụ huynh có nhiều con, mỗi con có nhiều máy. Cột kiểu MaHoa được mã hóa AES-GCM trong tệp database.
Thời gian lưu dạng chữ ISO, luôn theo giờ Việt Nam và tới giây, nên so sánh chữ cũng là so sánh thời gian.
"""

from sqlalchemy import JSON, Boolean, Column, ForeignKey, Index, Integer, MetaData, String, Table

from server.mat_ma import MaHoa, MaHoaTep

meta = MetaData()


def _con(**kem):
    return Column("child_id", ForeignKey("children.id"), nullable=False, **kem)


accounts = Table(
    "accounts", meta,
    Column("id", Integer, primary_key=True),
    Column("role", String, nullable=False),  # parent | child-view | admin
    Column("email", MaHoa("accounts.email"), nullable=False),
    Column("email_hash", String, nullable=False, unique=True),  # để tìm theo email mà không cần giải mã cả bảng
    Column("name", MaHoa("accounts.name"), nullable=False),
    Column("status", String, nullable=False),  # active | locked (do admin khóa)
    Column("created_at", String, nullable=False),
    Column("password_hash", String, nullable=False),
    Column("recovery_hash", String),
    Column("totp_secret", MaHoa("accounts.totp_secret")),  # có là đã bật xác thực hai bước (Q39)
    Column("totp_step", Integer),  # nhịp 30 giây của mã vừa dùng, để một mã không dùng được hai lần
)
children = Table(
    "children", meta,
    Column("id", Integer, primary_key=True),
    Column("parent_id", ForeignKey("accounts.id"), nullable=False, index=True),
    Column("account_id", ForeignKey("accounts.id"), nullable=False, unique=True),
    Column("name", MaHoa("children.name"), nullable=False),
    Column("age", Integer, nullable=False),
    Column("avatar", String, nullable=False),
    Column("pause_until", String),  # ba mẹ cho tạm nghỉ mọi kiểm soát tới lúc này (Q38)
    Column("data_deleted_at", String),  # sự kiện cũ hơn mốc này bị từ chối, để máy đang mất mạng không gửi bù lên lại
)
devices = Table(
    "devices", meta,
    Column("id", Integer, primary_key=True),
    _con(index=True),
    Column("name", MaHoa("devices.name"), nullable=False),
    Column("windows_user", MaHoa("devices.windows_user"), nullable=False),
    Column("secret_hash", String, nullable=False),
    Column("last_seen", String, nullable=False),
    Column("locked_by_parent", Boolean, nullable=False),
    Column("revoked_at", String),  # đã gỡ: giữ dòng để từ chối token cũ của máy đó
    Column("fingerprint", String),  # dấu vân của mã cài đặt Windows, để ghép lại đúng máy cũ thì thay bản ghép cũ
    # Máy tự báo ở mỗi nhịp tim (mục 4.3 của đề)
    Column("state", String),  # mo | khoa | ngoai_lich | het_gio
    Column("used_sec", Integer),
    Column("policy_version", Integer),
)
policies = Table(
    "policies", meta,
    Column("id", Integer, primary_key=True),
    _con(unique=True),
    Column("version", Integer, nullable=False),
    Column("timezone", String, nullable=False),
    Column("quota_weekday", Integer, nullable=False),
    Column("quota_weekend", Integer, nullable=False),
    Column("schedule", JSON, nullable=False),
    Column("categories", JSON, nullable=False),
    Column("limits", JSON, nullable=False, server_default="{}"),  # {nhóm: số phút một ngày}, không có là không giới hạn (Q29)
    Column("web_groups", JSON, nullable=False, server_default="{}"),  # {tên miền: nhóm} ba mẹ tự xếp, thắng bảng phan_loai.csv (Q34)
    Column("eye_break", Boolean, nullable=False, server_default="1"),  # nhắc nghỉ mắt 20-20-20 (Q37)
)
policy_apps = Table(
    "policy_apps", meta,
    Column("policy_id", ForeignKey("policies.id"), primary_key=True),
    Column("sha256", String, primary_key=True),
    Column("name", String, nullable=False),
    Column("category", String, nullable=False),
    Column("action", String, nullable=False),
    Column("exe", String),  # tên tệp, để nhận ra ứng dụng vừa tự cập nhật
    Column("added_at", String),  # lúc máy của bé báo lần đầu
)
policy_domains = Table(
    "policy_domains", meta,
    Column("policy_id", ForeignKey("policies.id"), primary_key=True),
    Column("domain", String, primary_key=True),
    Column("action", String, nullable=False),
)
# Đúng 7 trường của mục F3, nên không có cột id.
events = Table(
    "events", meta,
    Column("ts", String, nullable=False),
    Column("device_id", ForeignKey("devices.id"), nullable=False),
    _con(),
    Column("type", String, nullable=False),
    Column("subject", MaHoa("events.subject"), nullable=False),
    Column("duration_sec", Integer, nullable=False),
    Column("policy_id", ForeignKey("policies.id"), nullable=False),
    Index("ix_events_child_ts", "child_id", "ts"),
    Index("ix_events_ts", "ts"),
)
batches = Table(  # lô sự kiện đã nhận: gặp lại khóa cũ thì không ghi thêm
    "batches", meta,
    Column("device_id", ForeignKey("devices.id"), primary_key=True),
    Column("key", String, primary_key=True),
    Column("at", String, nullable=False),
)
kept_usage = Table(  # Q15: số giây đã dùng và được cộng hôm nay, giữ lại khi lịch sử bị xóa
    "kept_usage", meta,
    Column("child_id", ForeignKey("children.id"), primary_key=True),
    Column("day", String, nullable=False),
    Column("used_sec", Integer, nullable=False),
    Column("granted_sec", Integer, nullable=False),
    Column("by_group", JSON, nullable=False, server_default="{}"),
)
tasks = Table(  # nhiệm vụ ba mẹ giao, làm xong được thưởng giờ (Q36)
    "tasks", meta,
    Column("id", Integer, primary_key=True),
    _con(index=True),
    Column("text", MaHoa("tasks.text"), nullable=False),
    Column("minutes", Integer, nullable=False),
    Column("created_at", String, nullable=False),
    Column("status", String, nullable=False),  # open | done (con báo xong) | approved | cancelled
    Column("done_at", String),
    Column("answered_at", String),
    sqlite_autoincrement=True,
)
messages = Table(  # ba mẹ nhắn cho con (Q35)
    "messages", meta,
    Column("id", Integer, primary_key=True),
    _con(index=True),
    Column("text", MaHoa("messages.text"), nullable=False),
    Column("sent_at", String, nullable=False),
    Column("shown_at", String),  # tin của ba mẹ: lúc máy của con báo đã hiện; tin của con: lúc ba mẹ mở xem
    Column("from_child", Boolean, nullable=False, server_default="0"),
    sqlite_autoincrement=True,  # máy của con nhớ số lớn nhất đã hiện, nên không dùng lại id cũ
)
files = Table(  # ảnh và giọng nói kèm một tin nhắn, hoặc ảnh con nộp cho một nhiệm vụ (Q35, Q40)
    "files", meta,
    Column("id", Integer, primary_key=True),
    _con(index=True),
    Column("message_id", ForeignKey("messages.id"), index=True),
    Column("task_id", ForeignKey("tasks.id"), index=True),
    Column("kind", String, nullable=False),  # anh | tieng
    Column("mime", String, nullable=False),
    Column("data", MaHoaTep("files.data"), nullable=False),
    Column("created_at", String, nullable=False),
    sqlite_autoincrement=True,
)
requests = Table(
    "requests", meta,
    Column("id", Integer, primary_key=True),
    _con(index=True),
    Column("device_id", ForeignKey("devices.id")),
    Column("kind", String, nullable=False),  # more_time | wrong_block
    Column("minutes", Integer),
    Column("subject", MaHoa("requests.subject"), nullable=False),
    Column("reason", MaHoa("requests.reason"), nullable=False),
    Column("created_at", String, nullable=False),
    Column("status", String, nullable=False),  # pending | approved | denied
    Column("granted_minutes", Integer),
    Column("reply", MaHoa("requests.reply"), nullable=False),
    Column("answered_at", String),
    Column("answered_by", ForeignKey("accounts.id")),
    sqlite_autoincrement=True,  # không dùng lại id cũ: trang mở từ trước không trả lời nhầm yêu cầu mới
)
enrollments = Table(
    "enrollments", meta,
    _con(primary_key=True),  # mỗi con chỉ một mã còn dùng được
    Column("code_hash", String, nullable=False, unique=True),
    Column("expires_at", String, nullable=False),
)
sessions = Table(
    "sessions", meta,
    Column("token_hash", String, primary_key=True),
    Column("account_id", ForeignKey("accounts.id"), nullable=False, index=True),
    Column("expires_at", String, nullable=False),
)
login_attempts = Table(  # theo email người ta gõ, kể cả email không có thật, để không lộ email nào có tài khoản
    "login_attempts", meta,
    Column("email_hash", String, primary_key=True),
    Column("fails", Integer, nullable=False),
    Column("last_at", String, nullable=False),
    Column("locked_until", String),
)
audit = Table(
    "audit", meta,
    Column("id", Integer, primary_key=True),
    Column("ts", String, nullable=False, index=True),
    Column("actor_id", ForeignKey("accounts.id")),  # trống khi do máy của bé báo lên (Q9)
    Column("device_id", ForeignKey("devices.id")),
    Column("ip", String, nullable=False),
    Column("child_id", ForeignKey("children.id"), index=True),
    Column("field", String, nullable=False),
    Column("old", MaHoa("audit.old"), nullable=False),
    Column("new", MaHoa("audit.new"), nullable=False),
)
admin_log = Table(
    "admin_log", meta,
    Column("id", Integer, primary_key=True),
    Column("ts", String, nullable=False),
    Column("actor_id", ForeignKey("accounts.id"), nullable=False),
    Column("ip", String, nullable=False),
    Column("account_id", ForeignKey("accounts.id"), nullable=False),
    Column("action", String, nullable=False),  # lock | unlock
)
settings = Table(
    "settings", meta,
    Column("name", String, primary_key=True),
    Column("value", MaHoa("settings.value"), nullable=False),
)
