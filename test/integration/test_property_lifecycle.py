import pytest
from fastapi import status


@pytest.mark.integration
def test_property_full_crud_lifecycle(authenticated_client):
    # 1. CREATE Property
    create_payload = {
        "name": "Sapphire Heights Residence",
        "address": "777 Emerald Avenue, District 9",
        "currentTenant": 2,
        "maxTenant": 12,
        "acquiredDate": "2026-01-10",
        "standBy": False
    }
    create_res = authenticated_client.post("/api/v1/properties", json=create_payload)
    assert create_res.status_code == status.HTTP_201_CREATED
    create_data = create_res.json()
    assert create_data["status"] is True
    assert create_data["message"] == "Property saved successfully"
    property_id = create_data["data"]["_id"]
    assert len(property_id) == 24

    # 2. READ Property by ID
    get_res = authenticated_client.get(f"/api/v1/properties/{property_id}")
    assert get_res.status_code == status.HTTP_200_OK
    get_data = get_res.json()
    assert get_data["data"]["name"] == "Sapphire Heights Residence"
    assert get_data["data"]["_id"] == property_id

    # 3. UPDATE Property (PATCH)
    update_payload = {
        "name": "Sapphire Heights Residence - Phase 2",
        "address": "777 Emerald Avenue, District 9",
        "currentTenant": 5,
        "maxTenant": 15,
        "acquiredDate": "2026-01-10",
        "standBy": True
    }
    update_res = authenticated_client.patch(f"/api/v1/properties/{property_id}", json=update_payload)
    assert update_res.status_code == status.HTTP_200_OK
    update_data = update_res.json()
    assert update_data["data"]["name"] == "Sapphire Heights Residence - Phase 2"
    assert update_data["data"]["currentTenant"] == 5

    # 4. LIST Properties
    list_res = authenticated_client.get("/api/v1/properties")
    assert list_res.status_code == status.HTTP_200_OK
    properties = list_res.json()["data"]
    assert any(p["_id"] == property_id for p in properties)

    # 5. DELETE Property (Soft Delete)
    del_res = authenticated_client.delete(f"/api/v1/properties/{property_id}")
    assert del_res.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]

    # 6. VERIFY SOFT DELETE
    post_del_get = authenticated_client.get(f"/api/v1/properties/{property_id}")
    assert post_del_get.json()["data"] is None

    post_del_list = authenticated_client.get("/api/v1/properties")
    assert not any(p["_id"] == property_id for p in post_del_list.json()["data"])
