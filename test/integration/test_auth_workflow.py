import pytest
from fastapi import status


@pytest.mark.integration
def test_full_login_and_token_authentication_flow(unauthenticated_client, seeded_user):
    # Step 1: Attempt to access protected endpoint without token -> 401
    unauth_response = unauthenticated_client.get("/api/v1/properties")
    assert unauth_response.status_code == status.HTTP_401_UNAUTHORIZED

    # Step 2: Attempt login with invalid credentials -> 401
    bad_login = unauthenticated_client.post(
        "/login",
        data={"username": seeded_user["username"], "password": "WrongPassword"}
    )
    assert bad_login.status_code == status.HTTP_401_UNAUTHORIZED
    assert bad_login.json()["detail"] == "Incorrect username or password"

    # Step 3: Login with correct credentials -> 200 and receive bearer token
    good_login = unauthenticated_client.post(
        "/login",
        data={"username": seeded_user["username"], "password": "IntegrationPass123!"}
    )
    assert good_login.status_code == status.HTTP_200_OK
    token_payload = good_login.json()
    assert "access_token" in token_payload
    assert token_payload["token_type"] == "bearer"
    token = token_payload["access_token"]

    # Step 4: Use the newly acquired token to access protected endpoint -> 200 OK
    auth_headers = {"Authorization": f"Bearer {token}"}
    protected_response = unauthenticated_client.get("/api/v1/properties", headers=auth_headers)
    assert protected_response.status_code == status.HTTP_200_OK
    assert protected_response.json()["status"] is True


@pytest.mark.integration
def test_malformed_token_rejected(unauthenticated_client):
    invalid_headers = {"Authorization": "Bearer not.a.valid.jwt.token"}
    response = unauthenticated_client.get("/api/v1/properties", headers=invalid_headers)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
