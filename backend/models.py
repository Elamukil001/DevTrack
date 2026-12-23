from datetime import date
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]


class Login(Base):
    __tablename__ = "sessions"
    digest: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    expires: Mapped[int]


class Owned:
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)


class Project(Owned, Base):
    __tablename__ = "projects"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    description: Mapped[str]


class Task(Owned, Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"))
    priority: Mapped[str]
    status: Mapped[str]
    deadline: Mapped[date | None]
    completed_on: Mapped[date | None]


class Snippet(Owned, Base):
    __tablename__ = "snippets"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    language: Mapped[str]
    code: Mapped[str]


class Study(Owned, Base):
    __tablename__ = "learning"
    id: Mapped[int] = mapped_column(primary_key=True)
    technology: Mapped[str]
    topic: Mapped[str]
    hours: Mapped[float]
    progress: Mapped[int]
