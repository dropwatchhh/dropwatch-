import base64

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from app.kalshi.auth import KalshiSigner


def _signer() -> tuple[KalshiSigner, rsa.RSAPrivateKey]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return KalshiSigner("kid-123", key), key


def test_signature_verifies_and_excludes_query() -> None:
    signer, key = _signer()
    h = signer.headers(
        "get", "https://x.test/trade-api/v2/markets?status=open", timestamp_ms=1700000000000
    )
    message = b"1700000000000GET/trade-api/v2/markets"
    key.public_key().verify(
        base64.b64decode(h["KALSHI-ACCESS-SIGNATURE"]),
        message,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
        hashes.SHA256(),
    )
    assert h["KALSHI-ACCESS-KEY"] == "kid-123"


def test_repr_hides_key() -> None:
    signer, _ = _signer()
    assert "kid-123" not in repr(signer) and "PRIVATE" not in repr(signer)
