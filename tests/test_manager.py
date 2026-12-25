import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from wolf_jwt import (
    ExpiredToken, InvalidSignature, InvalidToken, JWTManager)


def create_manager():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return JWTManager(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption()),
        key.public_key().public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo))


@pytest.fixture(scope="module")
def manager():
    return create_manager()


def test_valid_token(manager):
    token = manager.get_token({"user": "john"})
    assert manager.verify_token(token)["user"] == "john"


def test_token_of_another_key(manager):
    token = create_manager().get_token({"user": "john"})
    with pytest.raises(InvalidSignature):
        manager.verify_token(token)


def test_expired_token(manager):
    token = manager.get_token({"user": "john"}, delta=-1)
    with pytest.raises(ExpiredToken):
        manager.verify_token(token)


def test_malformed_token(manager):
    with pytest.raises(InvalidToken):
        manager.verify_token("not a token")
