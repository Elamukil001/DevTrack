import os
import subprocess
import sys

import pytest
from sqlalchemy.schema import CreateTable

from database import Base


@pytest.mark.parametrize("url", ["sqlite://", os.getenv("TEST_POSTGRES_URL")])
def test_demo(url):
    if not url:
        pytest.skip("Requires a disposable TEST_POSTGRES_URL")
    # Run startup twice with isolated settings, even when a local .env exists.
    subprocess.run([sys.executable, "-c", """
from fastapi.testclient import TestClient
from main import app
for _ in range(2):
    with TestClient(app) as client:
        assert client.get('/health').json() == {'status': 'ok', 'demo': True}
        for path, count in [('projects', 2), ('tasks', 13), ('snippets', 2), ('learning', 3)]:
            url = '/' + path
            rows = client.get(url).json()
            assert len(rows) == count
            item = url + '/' + str(rows[0]['id'])
            assert client.get(item).json() == rows[0]
            for method in ('POST', 'PUT', 'PATCH', 'DELETE'):
                response = client.request(method, url if method == 'POST' else item, json=rows[0])
                assert response.status_code == 403
            assert client.get(url).json() == rows
"""], env={**os.environ, "DEMO_MODE": "true", "DATABASE_URL": url}, check=True)


def test_postgres_driver():
    from sqlalchemy import create_engine
    import models  # register all tables

    dialect = create_engine("postgresql+psycopg://").dialect
    assert dialect.driver == "psycopg"
    assert len(Base.metadata.tables) == 4
    for table in Base.metadata.sorted_tables:
        assert "CREATE TABLE" in str(CreateTable(table).compile(dialect=dialect))
