import uuid
import time

import pytest

from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    TokenPayloadInvalid,
)


def test_password_hash_is_not_plaintext():
    hashed = hash_password("SuperSecret123")
    assert hashed != "SuperSecret123"


def test_correct_password_verifies():
    hashed = hash_password("SuperSecret123")
    assert verify_password("SuperSecret123", hashed) is True


def test_incorrect_password_fails():
    hashed = hash_password("SuperSecret123")
    assert verify_password("WrongPassword", hashed) is False


def test_access_token_roundtrip():
    user_id = uuid.uuid4()
    token = create_access_token(user_id, "analyst")
    payload = decode_token(token)
    assert payload["sub"] == str(user_id)
    assert payload["role"] == "analyst"
    assert payload["type"] == "access"


def test_refresh_token_has_unique_jti():
    user_id = uuid.uuid4()
    token_a, _ = create_refresh_token(user_id)
    token_b, _ = create_refresh_token(user_id)
    assert decode_token(token_a)["jti"] != decode_token(token_b)["jti"]


def test_tampered_token_is_rejected():
    user_id = uuid.uuid4()
    token = create_access_token(user_id, "analyst")
    tampered = token[:-1] + ("A" if token[-1] != "A" else "B")
    with pytest.raises(TokenPayloadInvalid):
        decode_token(tampered)
