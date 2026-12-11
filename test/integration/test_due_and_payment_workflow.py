import pytest
from fastapi import status


@pytest.mark.integration
def test_due_and_payment_full_workflow(authenticated_client):
    # 1. Create a Due record with breakdowns
    due_payload = {
        "property": "Prop-Pinecrest",
        "totalAmount": 1850.0,
        "dueDate": "2026-05-05",
        "dueFor": "Rent and Utilities May 2026",
        "electricity": 200.0,
        "water": 100.0,
        "breakdown": [
            {
                "amount": 1550.0,
                "electricity": 200.0,
                "name": "Unit 301",
                "water": 100.0
            }
        ]
    }
    due_res = authenticated_client.post("/api/v1/dues", json=due_payload)
    assert due_res.status_code == status.HTTP_201_CREATED
    due_id = due_res.json()["data"]["_id"]

    # 2. Verify Due in list
    dues_list = authenticated_client.get("/api/v1/dues")
    assert dues_list.status_code == status.HTTP_200_OK
    assert any(d["_id"] == due_id for d in dues_list.json()["data"])

    # 3. Create a Payment for this tenant/property
    payment_payload = {
        "paymentDate": "2026-05-04",
        "amount": 1850.0,
        "paymentFor": "May Rent and Utilities",
        "tenant": "Tenant-Unit301",
        "property": "Prop-Pinecrest"
    }
    pay_res = authenticated_client.post("/api/v1/payments", json=payment_payload)
    assert pay_res.status_code == status.HTTP_201_CREATED
    payment_id = pay_res.json()["data"]["_id"]

    # 4. Query Payments filtered by tenant and property
    pay_query = authenticated_client.get("/api/v1/payments?paid_by=Tenant-Unit301&property=Prop-Pinecrest")
    assert pay_query.status_code == status.HTTP_200_OK
    payments = pay_query.json()["data"]
    assert len(payments) == 1
    assert payments[0]["_id"] == payment_id
    assert payments[0]["amount"] == 1850.0

    # 5. Clean up / Soft-delete records
    del_pay = authenticated_client.delete(f"/api/v1/payments/{payment_id}")
    assert del_pay.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]

    del_due = authenticated_client.delete(f"/api/v1/dues/{due_id}")
    assert del_due.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]
