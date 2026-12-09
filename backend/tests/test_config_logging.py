import logging

import pytest
from fastapi.testclient import TestClient

from app.config import DEMO_BASE_URL, Settings
from app.logging_setup import JsonFormatter, redact


def test_defaults_are_safe() -> None:
    s = Settings()
    assert s.kalshi_base_url == DEMO_BASE_URL and s.trading_enabled is False


def test_prod_requires_explicit_opt_in() -> None:
    with pytest.raises(ValueError):
        _ = Settings(kalshi_env="prod").kalshi_base_url
    assert "demo" not in Settings(kalshi_env="prod", kalshi_allow_prod=True).kalshi_base_url


def test_secrets_not_in_repr() -> None:
    s = Settings(kalshi_key_id="abc123", database_url="postgresql://u:pw@h/db")  # type: ignore[arg-type]
    assert "abc123" not in repr(s) and "pw@" not in repr(s)


def test_redaction() -> None:
    pem = "-----BEGIN RSA PRIVATE KEY-----\nMIIabc\n-----END RSA PRIVATE KEY-----"
    out = redact(f"{pem} password=hunter2 postgresql://u:pw@h/db KALSHI-ACCESS-KEY: kid")
    assert "MIIabc" not in out and "hunter2" not in out and "pw@" not in out and "kid" not in out


def test_json_formatter_redacts() -> None:
    rec = logging.LogRecord("t", logging.INFO, "f", 1, "token=abc", None, None)
    assert "abc" not in JsonFormatter().format(rec)


def test_health() -> None:
    from app.main import app

    r = TestClient(app).get("/health")
    assert r.json() == {"status": "ok", "kalshi_env": "demo", "trading_enabled": False}
