import app.model.payment_model as payment_model
import mongomock
import pytest
from datetime import date


@pytest.fixture
def mock_collection(monkeypatch):
    client = mongomock.MongoClient()
    db = client["prop-mgmt"]
    collection = db[payment_model.table]
    monkeypatch.setattr(payment_model, "collection", collection)
    return collection


def test_save_and_find_payment(mock_collection):
    payment = {
        "tenant": "Tenant-1",
        "property": "Prop-1",
        "amount": 500.0,
        "paymentFor": "May Rent",
        "paymentDate": date(2026, 5, 2)
    }
    result = payment_model.save(payment)
    assert result.inserted_id is not None

    found = payment_model.find_one(str(result.inserted_id))
    assert found is not None
    assert found["tenant"] == "Tenant-1"
    assert found["amount"] == 500.0


def test_find_all_filtered_by_paid_by_and_property(mock_collection):
    p1 = {"tenant": "Tenant-A", "property": "Prop-1", "amount": 100.0, "deleted": False}
    p2 = {"tenant": "Tenant-B", "property": "Prop-2", "amount": 200.0, "deleted": False}
    mock_collection.insert_one(p1)
    mock_collection.insert_one(p2)

    res_tenant = payment_model.find_all(paid_by="Tenant-A")
    assert len(res_tenant) == 1
    assert res_tenant[0]["tenant"] == "Tenant-A"

    res_prop = payment_model.find_all(property="Prop-2")
    assert len(res_prop) == 1
    assert res_prop[0]["property"] == "Prop-2"


def test_delete_payment(mock_collection):
    inserted = mock_collection.insert_one({"tenant": "Tenant-X", "amount": 300.0})
    payment_id = str(inserted.inserted_id)

    payment_model.delete(payment_id)
    assert payment_model.find_one(payment_id) is None
