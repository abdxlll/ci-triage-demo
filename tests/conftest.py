import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app, get_conn


@pytest.fixture
def conn(tmp_path):
    """A connection to a fresh, empty database for each test."""
    c = db.connect(tmp_path / "test.db")
    yield c
    c.close()


@pytest.fixture
def client(tmp_path):
    """A TestClient whose requests use a temporary database instead of tasks.db."""
    path = tmp_path / "api.db"

    def override_get_conn():
        c = db.connect(path)
        try:
            yield c
        finally:
            c.close()

    app.dependency_overrides[get_conn] = override_get_conn
    with TestClient(app) as c:
        yield c
    # Reset so overrides don't leak into other tests.
    app.dependency_overrides.clear()
