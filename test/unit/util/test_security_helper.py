import jwt
import os
from app.util.security_helper import (
    create_access_token,
    get_password_hash,
    verify_password
)


def test_password_hash_and_verification():
    plain = "MySecretPassword123"
    hashed = get_password_hash(plain)

    assert hashed != plain
    assert verify_password(plain, hashed) is True
    assert verify_password("wrong_password", hashed) is False


def test_create_access_token_payload():
    payload = {"sub": "johndoe"}
    token = create_access_token(payload)

    assert isinstance(token, str)
    assert len(token) > 0
    assert "exp" not in payload

    secret = os.getenv("SECRET_KEY", "")
    algo = os.getenv("ALGORITHM", "")
    decoded = jwt.decode(token, secret, algorithms=[algo])
    assert decoded["sub"] == "johndoe"
    assert "exp" in decoded
