import pytest
from unittest.mock import MagicMock
from fastapi import status
import app.controller.payment_controller as controller


def test_get_payments(client, monkeypatch):
    mock_payments = [{"_id": "64f1a2b3c4d5e6f7a8b9c0d1", "tenant": "Tenant-1", "amount": 600.0}]
    monkeypatch.setattr(controller.repository, "find_all", lambda *args: mock_payments)

    res = client.get("/api/v1/payments")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["status"] is True
    assert len(body["data"]) == 1


def test_save_payment(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.inserted_id = "64f1a2b3c4d5e6f7a8b9c0d5"
    monkeypatch.setattr(controller.repository, "save", lambda _: mock_result)

    payload = {
        "paymentDate": "2026-06-01",
        "amount": 750.0,
        "paymentFor": "June Rent",
        "tenant": "Tenant-A",
        "property": "Prop-Alpha"
    }
    res = client.post("/api/v1/payments", json=payload)
    assert res.status_code == status.HTTP_201_CREATED
    body = res.json()
    assert body["status"] is True
    assert body["data"]["_id"] == "64f1a2b3c4d5e6f7a8b9c0d5"


def test_delete_payment(client, monkeypatch):
    monkeypatch.setattr(controller.repository, "delete", lambda _: None)

    res = client.delete("/api/v1/payments/64f1a2b3c4d5e6f7a8b9c0d1")
    assert res.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.parametrize(
    "query_string",
    [
        "",
        "?paid_by=Tenant-1",
        "?property=Prop-1",
        "?paid_by=&property=Prop-1",
        "?paid_by=Tenant-1&property=",
        "?paid_by=%20%20&property=Prop-1",
        "?paid_by=Tenant-1&property=%20%20",
    ],
)
def test_get_public_payments_returns_no_data_when_either_param_blank(
    unauthenticated_client, monkeypatch, query_string
):
    called = False

    def fail_if_called(*_args):
        nonlocal called
        called = True
        return [{"_id": "1", "tenant": "Tenant-1"}]

    monkeypatch.setattr(controller.repository, "find_all", fail_if_called)

    res = unauthenticated_client.get(f"/api/v1/public/payments{query_string}")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["status"] is True
    assert body["message"] == "No payment found"
    assert body["data"] == []
    assert called is False


def test_get_public_payments_returns_data_when_both_params_provided(
    unauthenticated_client, monkeypatch
):
    mock_payments = [{"_id": "64f1a2b3c4d5e6f7a8b9c0d1", "tenant": "Tenant-1", "amount": 600.0}]
    monkeypatch.setattr(controller.repository, "find_all", lambda *args: mock_payments)

    res = unauthenticated_client.get("/api/v1/public/payments?paid_by=Tenant-1&property=Prop-1")
    assert res.status_code == status.HTTP_200_OK
    body = res.json()
    assert body["status"] is True
    assert body["message"] == "Payment found"
    assert body["data"] == mock_payments
