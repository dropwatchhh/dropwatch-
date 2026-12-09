"""JSON logging with secret redaction."""

import json
import logging
import re
from typing import Any

_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
    re.compile(r"(?i)(KALSHI-ACCESS-(?:KEY|SIGNATURE)\W+)[^\s,'\"}]+"),
    re.compile(r"(?i)(password|token|secret|api[_-]?key)(\W+)[^\s,'\"}]+"),
    re.compile(r"(?i)(postgres(?:ql)?(?:\+\w+)?://[^:/\s]+:)[^@\s]+(@)"),
]


def redact(text: str) -> str:
    text = _PATTERNS[0].sub("[REDACTED_PRIVATE_KEY]", text)
    text = _PATTERNS[1].sub(r"\1[REDACTED]", text)
    text = _PATTERNS[2].sub(r"\1\2[REDACTED]", text)
    return _PATTERNS[3].sub(r"\1[REDACTED]\2", text)


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "msg": redact(record.getMessage()),
        }
        if record.exc_info:
            payload["exc"] = redact(self.formatException(record.exc_info))
        return json.dumps(payload)


def setup_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level.upper())
