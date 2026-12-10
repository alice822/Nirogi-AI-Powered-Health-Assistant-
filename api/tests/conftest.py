import os
import tempfile

# Tests use their own database and key folder, never real data. Must run before the app is imported.
os.environ["NIROGI_DATA_DIR"] = tempfile.mkdtemp(prefix="nirogi-test-")
os.environ["NIROGI_DATABASE_URL"] = os.environ.get("NIROGI_TEST_DATABASE_URL", "postgresql+psycopg:///nirogi_test")

import itertools  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402

# Start every test run from empty tables.
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)
_counter = itertools.count(1)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def user_client(client):
    """A client already signed in as a fresh user."""
    r = client.post(
        "/auth/signup",
        json={"email": f"user{next(_counter)}@example.com", "name": "Test User", "password": "correct horse 99"},
    )
    assert r.status_code == 200
    return client
