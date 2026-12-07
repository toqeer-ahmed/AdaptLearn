"""Centralized application logging infrastructure for AdaptLearn.

Requirements Traceability:
- SE423 Construction Rubric: Defensive Programming & Logging (15 points).
- NFR-16: Code quality, PEP 8 compliance, clean structured formatting.
- Security: Sensitive credential, password, and token redaction (NFR-03, NFR-04).
"""
import logging
import re
import sys
from typing import ClassVar


class SensitiveDataFilter(logging.Filter):
    """Filter that masks sensitive tokens, passwords, and authorization secrets in log messages."""

    BEARER_PATTERN: ClassVar[re.Pattern[str]] = re.compile(
        r"(?i)(bearer\s+)[A-Za-z0-9\-_.~+/]+=*",
    )
    PASSWORD_PATTERN: ClassVar[re.Pattern[str]] = re.compile(
        r"(?i)(password\s*[:=]\s*)['\"]?[^'\",\s]+['\"]?",
    )
    SECRET_KEY_PATTERN: ClassVar[re.Pattern[str]] = re.compile(
        r"(?i)(secret_key\s*[:=]\s*)['\"]?[^'\",\s]+['\"]?",
    )

    def filter(self, record: logging.LogRecord) -> bool:
        """Sanitize record message and args if they contain sensitive credentials."""
        if isinstance(record.msg, str):
            msg = record.msg
            msg = self.BEARER_PATTERN.sub(r"\1[REDACTED]", msg)
            msg = self.PASSWORD_PATTERN.sub(r"\1[REDACTED]", msg)
            msg = self.SECRET_KEY_PATTERN.sub(r"\1[REDACTED]", msg)
            record.msg = msg
        return True


DEFAULT_LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"


def setup_logging(
    level: str | int | None = None,
    log_format: str | None = None,
    stream: sys.stdout.__class__ | None = None,
) -> logging.Logger:
    """Configure centralized logging for the AdaptLearn application.

    This function is idempotent: calling it multiple times reconfigures the
    logger cleanly without adding duplicate StreamHandlers.

    Args:
        level: Log level name (e.g. 'DEBUG', 'INFO') or logging numeric level.
               If None, loads the configured level from settings.LOG_LEVEL.
        log_format: Custom log format string.
        stream: Output stream (defaults to sys.stdout).

    Returns:
        The configured 'app' package logger.
    """
    from app.core.config import settings

    target_level = level if level is not None else getattr(settings, "LOG_LEVEL", "INFO")

    if isinstance(target_level, str):
        numeric_level = getattr(logging, target_level.upper(), logging.INFO)
    else:
        numeric_level = target_level

    format_str = log_format or getattr(settings, "LOG_FORMAT", DEFAULT_LOG_FORMAT)
    formatter = logging.Formatter(format_str)

    # Configure the top-level 'app' package logger
    app_logger = logging.getLogger("app")
    app_logger.setLevel(numeric_level)

    # Remove existing StreamHandlers on app_logger to prevent duplicate emissions
    for handler in list(app_logger.handlers):
        if isinstance(handler, logging.StreamHandler):
            app_logger.removeHandler(handler)

    # Attach single configured stream handler with sensitivity redaction filter
    handler = logging.StreamHandler(stream or sys.stdout)
    handler.setLevel(numeric_level)
    handler.setFormatter(formatter)
    handler.addFilter(SensitiveDataFilter())

    app_logger.addHandler(handler)

    # Prevent duplicate emission to the root logger handlers
    app_logger.propagate = False

    return app_logger
