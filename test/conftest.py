import mongomock
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.controller.security_controller import get_current_user
from app.schema.user_schema import User


@pytest.fixture
def mock_db():
    client = mongomock.MongoClient()
    return client["prop-mgmt"]


@pytest.fixture
def mock_user():
    return User(
        username="test_admin",
        email="admin@example.com"
    )


@pytest.fixture
def client(mock_user):
    app.dependency_overrides[get_current_user] = lambda: mock_user
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def unauthenticated_client():
    app.dependency_overrides.clear()
    with TestClient(app) as test_client:
        yield test_client
