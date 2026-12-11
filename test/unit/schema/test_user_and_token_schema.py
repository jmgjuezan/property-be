from app.schema.user_schema import User
from app.schema.token_schema import Token


def test_user_schema():
    user = User(username="admin_user", email="admin@example.com")
    assert user.username == "admin_user"
    assert user.email == "admin@example.com"


def test_user_schema_optional_email():
    user = User(username="admin_user")
    assert user.username == "admin_user"
    assert user.email is None


def test_token_schema():
    token = Token(access_token="abc.def.ghi", token_type="bearer")
    assert token.access_token == "abc.def.ghi"
    assert token.token_type == "bearer"
