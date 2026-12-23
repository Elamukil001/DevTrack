import os
import sqlite3
import subprocess
import sys


def test_upgrade(tmp_path):
    path = tmp_path / "legacy.db"

    def migrate(*args):
        subprocess.run([sys.executable, "-m", "alembic", *args], check=True,
                       env=dict(os.environ, DATABASE_URL=f"sqlite:///{path}", DEMO_MODE="false"))

    migrate("upgrade", "001")
    with sqlite3.connect(path) as db:
        db.execute("INSERT INTO projects VALUES (1, 'legacy', 'keep')")
        db.execute("DROP TABLE alembic_version")
    migrate("upgrade", "head")
    with sqlite3.connect(path) as db:
        assert db.execute("SELECT name, owner_id FROM projects").fetchone() == ("legacy", None)
    migrate("downgrade", "001")
    migrate("upgrade", "head")
    migrate("check")


def test_postgres_ci():
    import pytest
    url = os.getenv("TEST_POSTGRES_URL")
    if not url or os.getenv("GITHUB_ACTIONS") != "true":
        pytest.skip("Requires the disposable CI PostgreSQL service")
    for args in [("upgrade", "head"), ("check",), ("downgrade", "001"), ("upgrade", "head")]:
        subprocess.run([sys.executable, "-m", "alembic", *args], check=True,
                       env=dict(os.environ, DATABASE_URL=url, DEMO_MODE="false"))
