from alembic import op
import sqlalchemy as sa

revision = "002"
down_revision = "001"
resources = ("projects", "tasks", "learning", "snippets")


def upgrade():
    op.create_table("users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String, nullable=False, unique=True),
        sa.Column("password_hash", sa.String, nullable=False))
    op.create_table("sessions",
        sa.Column("digest", sa.String, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("expires", sa.Integer, nullable=False))
    for table in resources:
        # Inline REFERENCES avoids rebuilding SQLite tables with incoming keys.
        op.execute(f"ALTER TABLE {table} ADD COLUMN owner_id INTEGER REFERENCES users(id)")
        op.create_index(f"ix_{table}_owner_id", table, ["owner_id"])


def downgrade():
    if op.get_bind().scalar(sa.text("SELECT count(*) FROM users")):
        raise RuntimeError("Accounts exist. Restore a verified backup instead.")
    for table in reversed(resources):
        op.drop_index(f"ix_{table}_owner_id", table_name=table)
        op.drop_column(table, "owner_id")
    op.drop_table("sessions")
    op.drop_table("users")
