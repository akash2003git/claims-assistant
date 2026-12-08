import pytest
from fastapi.testclient import TestClient

from app.infra.db import pool
from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="function", autouse=True)
def clean_db(client):
    with pool.connection() as conn:
        conn.execute("TRUNCATE TABLE documents, traces RESTART IDENTITY CASCADE;")
        conn.commit()
    yield
