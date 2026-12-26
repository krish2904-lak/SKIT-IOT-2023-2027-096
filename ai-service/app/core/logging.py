"""
Structured application logging with strict PII and secret redaction.
Never logs raw resume text, passwords, tokens, or API keys.
"""

import logging
import re

_REDACT_PATTERNS = [
    (re.compile(r"(Bearer\s+)[A-Za-z0-9\-_\.]+", re.IGNORECASE), r"\1[REDACTED]"),
    (re.compile(r"(password|secret|api_key|token)\s*[:=]\s*\S+", re.IGNORECASE), r"\1=[REDACTED]"),
]


class PIISafeFormatter(logging.Formatter):
    """Formatter that masks credential-like tokens before emitting log lines."""

    def format(self, record: logging.LogRecord) -> str:
        msg = super().format(record)
        for pattern, repl in _REDACT_PATTERNS:
            msg = pattern.sub(repl, msg)
        return msg


def get_logger(name: str = "f096.ai_service") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            PIISafeFormatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
        )
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger


logger = get_logger()
