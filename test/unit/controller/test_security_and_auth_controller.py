import pytest
from fastapi import HTTPException, status
from app.controller.security_controller import get_current_user
from app.util.security_helper import create_access_token, get_password_hash
import app.main as main_app


def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == status.HTTP_200_OK
    assert res.json() == "ok"


def test_login_success(unauthenticated_client, monkeypatch):
    hashed = get_password_hash("CorrectPassword")
    mock_user = {
        "username": "alice",
        "password": hashed,
        "email": "alice@example.com"
    }
    monkeypatch.setattr(main_app.repository, "find_by_username", lambda _: mock_user)

    res = unauthenticated_client.post(
        "/login",
        data={"username": "alice", "password": "CorrectPassword"}
    )
    assert res.status_code == status.HTTP_200_OK
    data = res.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_failure_wrong_password(unauthenticated_client, monkeypatch):
    hashed = get_password_hash("CorrectPassword")
    mock_user = {
        "username": "alice",
        "password": hashed
    }
    monkeypatch.setattr(main_app.repository, "find_by_username", lambda _: mock_user)

    res = unauthenticated_client.post(
        "/login",
        data={"username": "alice", "password": "WrongPassword"}
    )
    assert res.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Incorrect username or password" in res.json()["detail"]


@pytest.mark.anyio
async def test_get_current_user_valid_token(monkeypatch):
    import app.controller.security_controller as sec_controller
    valid_token = create_access_token({"sub": "valid_user"})
    mock_user_data = {"username": "valid_user", "email": "valid@example.com"}
    monkeypatch.setattr(sec_controller.repository, "find_by_username", lambda _: mock_user_data)

    user = await get_current_user(token=valid_token)
    assert user.username == "valid_user"


@pytest.mark.anyio
async def test_get_current_user_invalid_token():
    with pytest.raises(HTTPException) as exc:
        await get_current_user(token="invalid.malformed.token")
    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED
