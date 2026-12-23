from datetime import date
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import DeclarativeBase
from alembic import op

revision = "001"
down_revision = None


class Base(DeclarativeBase):
    pass


class Project(Base):
    __tablename__ = "projects"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    description: Mapped[str]


class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    priority: Mapped[str]
    status: Mapped[str]
    deadline: Mapped[date | None]
    completed_on: Mapped[date | None]


class Snippet(Base):
    __tablename__ = "snippets"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    language: Mapped[str]
    code: Mapped[str]


class Study(Base):
    __tablename__ = "learning"
    id: Mapped[int] = mapped_column(primary_key=True)
    technology: Mapped[str]
    topic: Mapped[str]
    hours: Mapped[float]
    progress: Mapped[int]


def upgrade():
    Base.metadata.create_all(op.get_bind(), checkfirst=True)


def downgrade():
    # Keep all original tables, including pre-Alembic data.
    pass
