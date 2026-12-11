import app.model.tenant_model as tenant_model
import mongomock
import pytest
from datetime import date


@pytest.fixture
def mock_collection(monkeypatch):
    client = mongomock.MongoClient()
    db = client["prop-mgmt"]
    collection = db[tenant_model.table]
    monkeypatch.setattr(tenant_model, "collection", collection)
    return collection


def test_format_db_name():
    tenant = {
        "firstName": "john",
        "middleName": "william",
        "lastName": "doe",
        "nickname": "johnny"
    }
    formatted = tenant_model.format_db_name(tenant)
    assert formatted["firstName"] == "John"
    assert formatted["middleName"] == "William"
    assert formatted["lastName"] == "Doe"
    assert formatted["nickname"] == "Johnny"


def test_save_and_find_tenant(mock_collection):
    tenant = {
        "firstName": "jane",
        "middleName": None,
        "lastName": "smith",
        "nickname": None,
        "property": "Building-1",
        "moveInDate": date(2026, 1, 1),
        "rentAmount": 1200
    }
    result = tenant_model.save(tenant)
    assert result.inserted_id is not None

    found = tenant_model.find_one(str(result.inserted_id))
    assert found is not None
    assert found["firstName"] == "Jane"  # Title cased by format_db_name
    assert found["lastName"] == "Smith"


def test_find_all_tenants_with_filters(mock_collection):
    t1 = {
        "firstName": "Alice",
        "lastName": "Wonder",
        "property": "Prop-Alpha",
        "deleted": False
    }
    t2 = {
        "firstName": "Bob",
        "lastName": "Builder",
        "property": "Prop-Beta",
        "deleted": False
    }
    mock_collection.insert_one(t1)
    mock_collection.insert_one(t2)

    all_tenants = tenant_model.find_all()
    assert len(all_tenants) == 2

    prop_filtered = tenant_model.find_all(property="Prop-Alpha")
    assert len(prop_filtered) == 1
    assert prop_filtered[0]["firstName"] == "Alice"


def test_delete_tenant(mock_collection):
    inserted = mock_collection.insert_one({"firstName": "Charlie", "lastName": "Brown"})
    t_id = str(inserted.inserted_id)

    tenant_model.delete(t_id)
    assert tenant_model.find_one(t_id) is None
