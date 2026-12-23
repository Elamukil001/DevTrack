import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session

DB_PATH = Path(__file__).with_name("devtrack.db")
load_dotenv(DB_PATH.with_name(".env"))
mode = os.getenv("DEMO_MODE", "false").strip().lower()
if mode not in {"true", "false"}:
    raise ValueError("DEMO_MODE must be true or false")
DEMO_MODE = mode == "true"
RENDER = bool(os.getenv("RENDER"))
url = os.getenv("DATABASE_URL") or f"sqlite:///{DB_PATH}"
if url.startswith(("postgresql://", "postgres://")):
    url = "postgresql+psycopg://" + url.split("://", 1)[1]
if RENDER and (not url.startswith("postgresql+psycopg://") or
               "DEMO_MODE" not in os.environ):
    raise RuntimeError("Render requires explicit DEMO_MODE and PostgreSQL DATABASE_URL")

engine = create_engine(url, pool_pre_ping=True, hide_parameters=True,
                       connect_args={"sslmode": "require"} if RENDER else {})


def enable_foreign_keys(connection, _):
    connection.execute("PRAGMA foreign_keys=ON")


if engine.dialect.name == "sqlite":
    event.listen(engine, "connect", enable_foreign_keys)


class Base(DeclarativeBase):
    pass


def get_db():
    # Each request gets its own transaction and connection.
    with Session(engine) as db:
        yield db
