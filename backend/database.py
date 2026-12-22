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
if os.getenv("RENDER") and (not DEMO_MODE or not os.getenv("DATABASE_URL")):
    raise RuntimeError("Render requires DEMO_MODE=true and DATABASE_URL")

url = os.getenv("DATABASE_URL") or f"sqlite:///{DB_PATH}"
if url.startswith(("postgresql://", "postgres://")):
    url = "postgresql+psycopg://" + url.split("://", 1)[1]
if DEMO_MODE and url.startswith("sqlite:"):
    # Never serve a developer's SQLite file in public mode.
    from sqlalchemy.pool import StaticPool
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)
else:
    engine = create_engine(url, pool_pre_ping=True, hide_parameters=True)
    if DEMO_MODE:
        if engine.dialect.name != "postgresql":
            raise ValueError("Use PostgreSQL for a persistent demo")
        engine = engine.execution_options(schema_translate_map={None: "devtrack_demo"})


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
