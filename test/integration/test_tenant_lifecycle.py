import pytest
from fastapi import status


@pytest.mark.integration
def test_tenant_lifecycle_and_property_association(authenticated_client):
    # 1. Create a parent property
    prop_res = authenticated_client.post("/api/v1/properties", json={
        "name": "Oakridge Executive Suites",
        "address": "400 Oakridge Parkway, West End",
        "currentTenant": 0,
        "maxTenant": 5
    })
    assert prop_res.status_code == status.HTTP_201_CREATED
    prop_id = prop_res.json()["data"]["_id"]

    # 2. Create Tenant assigned to this property
    tenant_payload = {
        "firstName": "william",
        "middleName": "james",
        "lastName": "morrison",
        "nickname": "will",
        "property": prop_id,
        "moveInDate": "2026-04-01",
        "rentAmount": 1400
    }
    create_tenant_res = authenticated_client.post("/api/v1/tenants", json=tenant_payload)
    assert create_tenant_res.status_code == status.HTTP_201_CREATED
    tenant_data = create_tenant_res.json()["data"]
    tenant_id = tenant_data["_id"]

    # Verify format_db_name title cased the names
    assert tenant_data["firstName"] == "William"
    assert tenant_data["lastName"] == "Morrison"

    # 3. Query tenants filtered by property
    list_res = authenticated_client.get(f"/api/v1/tenants?property={prop_id}")
    assert list_res.status_code == status.HTTP_200_OK
    tenants = list_res.json()["data"]
    assert len(tenants) == 1
    assert tenants[0]["_id"] == tenant_id
    assert tenants[0]["property"] == prop_id

    # 4. Soft delete the tenant
    del_res = authenticated_client.delete(f"/api/v1/tenants/{tenant_id}")
    assert del_res.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]

    # 5. Verify tenant is no longer returned in query
    post_del_res = authenticated_client.get(f"/api/v1/tenants?property={prop_id}")
    assert len(post_del_res.json()["data"]) == 0
