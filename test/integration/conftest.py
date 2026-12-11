import mongomock
import pytest
from fastapi.testclient import TestClient
from app.main import app
import app.model.property_model as property_model
import app.model.tenant_model as tenant_model
import app.model.due_model as due_model
import app.model.payment_model as payment_model
import app.model.exclusion_model as exclusion_model
import app.model.user_model as user_model
from app.util.security_helper import get_password_hash, create_access_token


@pytest.fixture(scope="session")
def shared_test_db():
    client = mongomock.MongoClient()
    db = client["prop-mgmt-integration-test"]
    return db


@pytest.fixture(autouse=True)
def wire_models_to_test_db(shared_test_db, monkeypatch):
    """Wire all models to the isolated test database collections."""
    monkeypatch.setattr(property_model, "collection", shared_test_db[property_model.table])
    monkeypatch.setattr(tenant_model, "collection", shared_test_db[tenant_model.table])
    monkeypatch.setattr(due_model, "collection", shared_test_db[due_model.table])
    monkeypatch.setattr(payment_model, "collection", shared_test_db[payment_model.table])
    monkeypatch.setattr(exclusion_model, "collection", shared_test_db[exclusion_model.table])
    monkeypatch.setattr(user_model, "collection", shared_test_db[user_model.table])

    # Clean collections before each test run
    for collection in [
        property_model.collection,
        tenant_model.collection,
        due_model.collection,
        payment_model.collection,
        exclusion_model.collection,
        user_model.collection,
    ]:
        collection.delete_many({})


@pytest.fixture
def seeded_user(shared_test_db):
    user_record = {
        "username": "integration_admin",
        "email": "admin@integration.test",
        "password": get_password_hash("IntegrationPass123!"),
        "deleted": False
    }
    user_model.collection.insert_one(user_record)
    return user_record


@pytest.fixture
def auth_token(seeded_user):
    return create_access_token(data={"sub": seeded_user["username"]})


@pytest.fixture
def authenticated_client(auth_token):
    with TestClient(app) as client:
        client.headers.update({"Authorization": f"Bearer {auth_token}"})
        yield client


@pytest.fixture
def unauthenticated_client():
    with TestClient(app) as client:
        yield client
