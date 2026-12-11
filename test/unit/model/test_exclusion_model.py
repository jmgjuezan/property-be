import app.model.exclusion_model as exclusion_model
import mongomock
import pytest
from datetime import date, datetime


@pytest.fixture
def mock_collection(monkeypatch):
    client = mongomock.MongoClient()
    db = client["prop-mgmt"]
    collection = db[exclusion_model.table]
    monkeypatch.setattr(exclusion_model, "collection", collection)
    return collection


def test_save_and_find_exclusion(mock_collection):
    new_exclusion = {
        "name": "John Tenant",
        "property": "Building-1",
        "exclusionDate": date(2026, 6, 15)
    }
    result = exclusion_model.save(new_exclusion)
    assert result.inserted_id is not None

    found = exclusion_model.find_one(str(result.inserted_id))
    assert found is not None
    assert found["name"] == "John Tenant"
    assert found["property"] == "Building-1"


def test_find_all_with_filters(mock_collection):
    exc_1 = {
        "name": "Alice",
        "property": "Building-A",
        "exclusionDate": datetime(2026, 7, 1, 0, 0, 0),
        "deleted": False
    }
    exc_2 = {
        "name": "Bob",
        "property": "Building-B",
        "exclusionDate": datetime(2026, 8, 1, 0, 0, 0),
        "deleted": False
    }
    mock_collection.insert_one(exc_1)
    mock_collection.insert_one(exc_2)

    by_name = exclusion_model.find_all(name="Alice")
    assert len(by_name) == 1
    assert by_name[0]["name"] == "Alice"

    by_prop = exclusion_model.find_all(property="Building-B")
    assert len(by_prop) == 1
    assert by_prop[0]["name"] == "Bob"


def test_delete_exclusion(mock_collection):
    inserted = mock_collection.insert_one({"name": "Charlie", "property": "Building-C"})
    exc_id = str(inserted.inserted_id)

    exclusion_model.delete(exc_id)
    assert exclusion_model.find_one(exc_id) is None
