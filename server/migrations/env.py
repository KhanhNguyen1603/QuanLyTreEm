"""Alembic gọi tệp này. Kết nối do server/co_so.py đưa vào, nên không cần alembic.ini."""

from alembic import context

from server.bang import meta

context.configure(connection=context.config.attributes["connection"], target_metadata=meta)
with context.begin_transaction():
    context.run_migrations()
