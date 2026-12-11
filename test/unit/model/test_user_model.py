import app.model.user_model as user_model
import mongomock
import pytest


@pytest.fixture
def mock_collection(monkeypatch):
    client = mongomock.MongoClient()
    db = client["prop-mgmt"]
    collection = db[user_model.table]
    monkeypatch.setattr(user_model, "collection", collection)
    return collection


def test_find_by_username(mock_collection):
    mock_collection.insert_one({
        "username": "johndoe",
        "email": "john@example.com",
        "deleted": False
    })
    user = user_model.find_by_username("johndoe")
    assert user is not None
    assert user["username"] == "johndoe"
    assert user["email"] == "john@example.com"


def test_find_by_username_not_found(mock_collection):
    user = user_model.find_by_username("nonexistent")
    assert user is None


def test_find_by_username_ignores_deleted(mock_collection):
    mock_collection.insert_one({
        "username": "deleted_user",
        "deleted": True
    })
    user = user_model.find_by_username("deleted_user")
    assert user is None


def test_update_user_jwt(mock_collection):
    inserted = mock_collection.insert_one({"username": "testuser"})
    user_id = str(inserted.inserted_id)

    user_model.update(user_id, "token-uuid-123")
    updated = mock_collection.find_one(inserted.inserted_id)
    assert updated["jwt"] == "token-uuid-123"
