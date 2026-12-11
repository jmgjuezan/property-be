import app.model.due_model as due_model
import mongomock
import pytest
from datetime import date


@pytest.fixture
def mock_collection(monkeypatch):
    client = mongomock.MongoClient()
    db = client["prop-mgmt"]
    collection = db[due_model.table]
    monkeypatch.setattr(due_model, "collection", collection)
    return collection


def test_save_and_find_due(mock_collection):
    new_due = {
        "property": "Prop-1",
        "totalAmount": 1500.0,
        "dueDate": date(2026, 5, 1),
        "dueFor": "Rent May 2026",
    }
    result = due_model.save(new_due)
    assert result.inserted_id is not None

    found = due_model.find_one(str(result.inserted_id))
    assert found is not None
    assert found["property"] == "Prop-1"
    assert found["totalAmount"] == 1500.0
    assert found["dueDate"] == date(2026, 5, 1)


def test_find_all_dues_excludes_deleted(mock_collection):
    due_1 = {"property": "Prop-A", "dueDate": date(2026, 4, 1), "deleted": False}
    due_2 = {"property": "Prop-B", "dueDate": date(2026, 5, 1), "deleted": True}
    mock_collection.insert_one(due_1)
    mock_collection.insert_one(due_2)

    results = due_model.find_all()
    assert len(results) == 1
    assert results[0]["property"] == "Prop-A"


def test_update_due(mock_collection):
    inserted = mock_collection.insert_one({"property": "Old-Prop", "totalAmount": 1000.0})
    due_id = str(inserted.inserted_id)

    due_model.update(due_id, {"property": "Updated-Prop", "totalAmount": 1200.0})
    updated = due_model.find_one(due_id)
    assert updated["property"] == "Updated-Prop"
    assert updated["totalAmount"] == 1200.0


def test_delete_due_soft_deletes(mock_collection):
    inserted = mock_collection.insert_one({"property": "Prop-X"})
    due_id = str(inserted.inserted_id)

    due_model.delete(due_id)
    found_after_delete = due_model.find_one(due_id)
    assert found_after_delete is None

    raw_doc = mock_collection.find_one(inserted.inserted_id)
    assert raw_doc["deleted"] is True
