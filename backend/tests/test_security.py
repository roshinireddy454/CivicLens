import uuid

import pytest

from app.utils.security import create_access_token, decode_access_token, hash_password, verify_password


def test_password_hash_and_verify_roundtrip():
    plain = "S3curePassword!"
    hashed = hash_password(plain)

    assert hashed != plain
    assert verify_password(plain, hashed) is True
    assert verify_password("wrong-password", hashed) is False


def test_access_token_roundtrip():
    user_id = uuid.uuid4()
    token = create_access_token(subject=user_id, role="CITIZEN")

    payload = decode_access_token(token)

    assert payload["sub"] == str(user_id)
    assert payload["role"] == "CITIZEN"


def test_decode_rejects_tampered_token():
    token = create_access_token(subject=uuid.uuid4(), role="CITIZEN")
    tampered = token[:-1] + ("a" if token[-1] != "a" else "b")

    with pytest.raises(ValueError):
        decode_access_token(tampered)
