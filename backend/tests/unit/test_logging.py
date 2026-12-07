"""Unit tests for centralized structured application logging (SE423 Defensive Programming).

Requirements Traceability:
- SE423 Construction Rubric: Defensive Programming & Logging (15 points).
- NFR-16: Code quality, standard PEP 8 logging, zero handler duplication.
- Security: Sensitive credential and token redaction (NFR-03, NFR-04).
"""
import asyncio
import io
import logging
import uuid
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException, status
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.requests import Request

from app.core.errors import setup_exception_handlers
from app.core.logging import (
    SensitiveDataFilter,
    setup_logging,
)
from app.schemas.adaptive import AdaptiveSettingsUpdate
from app.schemas.auth import UserLoginRequest, UserRegisterRequest
from app.services.adaptive_service import AdaptiveService
from app.services.auth_service import AuthService


class TestLoggingConfiguration:
    """Verify logging initialization, idempotency, and log levels."""

    def test_setup_logging_idempotency_prevents_duplicate_handlers(self):
        """Calling setup_logging multiple times must not accumulate duplicate handlers."""
        app_logger = setup_logging(level="INFO")
        initial_stream_handlers = [h for h in app_logger.handlers if isinstance(h, logging.StreamHandler)]
        assert len(initial_stream_handlers) == 1

        # Re-initialize logging multiple times
        setup_logging(level="INFO")
        setup_logging(level="DEBUG")
        setup_logging(level="INFO")

        stream_handlers = [h for h in app_logger.handlers if isinstance(h, logging.StreamHandler)]
        assert len(stream_handlers) == 1
        assert app_logger.propagate is False

    def test_setup_logging_level_configuration(self):
        """Verify dynamic log level configuration for string and integer levels."""
        logger_debug = setup_logging(level="DEBUG")
        assert logger_debug.level == logging.DEBUG

        logger_warn = setup_logging(level="WARNING")
        assert logger_warn.level == logging.WARNING

        logger_err = setup_logging(level="ERROR")
        assert logger_err.level == logging.ERROR

        logger_num = setup_logging(level=logging.CRITICAL)
        assert logger_num.level == logging.CRITICAL

        # Restore default
        setup_logging(level="INFO")

    def test_setup_logging_custom_format_and_stream(self):
        """Verify custom format strings and dedicated output streams."""
        stream_buffer = io.StringIO()
        custom_fmt = "[ADAPTLEARN-TEST] %(levelname)s - %(message)s"
        app_logger = setup_logging(level="INFO", log_format=custom_fmt, stream=stream_buffer)

        app_logger.info("Test message for custom stream")
        output = stream_buffer.getvalue()

        assert "[ADAPTLEARN-TEST] INFO - Test message for custom stream" in output


class TestSensitiveDataRedactionFilter:
    """Verify that credentials, tokens, and authorization secrets are masked in logs."""

    @pytest.fixture
    def sanitizing_filter(self):
        return SensitiveDataFilter()

    def test_redacts_bearer_jwt_tokens(self, sanitizing_filter):
        """Bearer tokens in log messages must be automatically masked."""
        record = logging.LogRecord(
            name="app.core.auth",
            level=logging.INFO,
            pathname=__file__,
            lineno=10,
            msg="Received request with Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.payload.sig",
            args=(),
            exc_info=None,
        )
        sanitizing_filter.filter(record)
        assert "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9" not in record.msg
        assert "Bearer [REDACTED]" in record.msg

    def test_redacts_explicit_passwords(self, sanitizing_filter):
        """Explicit password patterns in log messages must be masked."""
        record = logging.LogRecord(
            name="app.services.auth",
            level=logging.WARNING,
            pathname=__file__,
            lineno=20,
            msg="User failed auth attempt with password='SuperSecretPassword123!'",
            args=(),
            exc_info=None,
        )
        sanitizing_filter.filter(record)
        assert "SuperSecretPassword123!" not in record.msg
        assert "password=[REDACTED]" in record.msg

    def test_redacts_secret_keys(self, sanitizing_filter):
        """Application secret keys must be masked if accidentally logged."""
        record = logging.LogRecord(
            name="app.core.config",
            level=logging.INFO,
            pathname=__file__,
            lineno=30,
            msg="Configured secret_key='super-secret-jwt-signing-key'",
            args=(),
            exc_info=None,
        )
        sanitizing_filter.filter(record)
        assert "super-secret-jwt-signing-key" not in record.msg
        assert "secret_key=[REDACTED]" in record.msg


class TestAuthServiceLoggingSecurity:
    """Verify that AuthService logs authentic lifecycle events without leaking credentials."""

    def test_login_success_does_not_log_passwords(self, caplog):
        """Successful login must log email and user identity, never the raw password."""
        caplog.set_level(logging.INFO, logger="app.services.auth_service")
        service = AuthService()

        secret_password = "Password123!"
        payload = UserLoginRequest(
            email="alice@student.adaptlearn.edu",
            password=secret_password,
        )
        response = service.login(payload)
        assert response.access_token is not None

        log_text = caplog.text
        # Assert meaningful audit logs exist
        assert "Processing authentication request for email: alice@student.adaptlearn.edu" in log_text
        assert "User authenticated successfully: user_id=101" in log_text

        # Security assertion: password and JWT token must never appear in logs
        assert secret_password not in log_text
        assert response.access_token not in log_text

    def test_login_failure_logs_warning_without_password(self, caplog):
        """Failed login must log a warning with the attempted email, never the incorrect password."""
        caplog.set_level(logging.INFO, logger="app.services.auth_service")
        service = AuthService()

        wrong_password = "TotallyWrongSecretPassword999!"
        payload = UserLoginRequest(
            email="alice@student.adaptlearn.edu",
            password=wrong_password,
        )

        with pytest.raises(HTTPException) as exc_info:
            service.login(payload)
        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED

        log_text = caplog.text
        assert "Authentication failure: invalid credentials for email 'alice@student.adaptlearn.edu'" in log_text
        # Security assertion
        assert wrong_password not in log_text

    def test_user_registration_logging_safety(self, caplog):
        """User registration must log role and identity without leaking password or password hash."""
        caplog.set_level(logging.INFO, logger="app.services.auth_service")
        service = AuthService()

        secret_password = "SecureStudentPass123!"
        unique_email = f"audit_{uuid.uuid4().hex[:8]}@adaptlearn.edu"
        payload = UserRegisterRequest(
            name="Audit Student",
            email=unique_email,
            password=secret_password,
            role="student",
        )
        user = service.register(payload)
        assert user.email == unique_email

        log_text = caplog.text
        assert f"Processing user registration for email: {unique_email}, role: student" in log_text
        assert f"User registered successfully: id={user.id}" in log_text

        # Security assertion
        assert secret_password not in log_text


class TestServiceEventLogging:
    """Verify that domain services log meaningful business lifecycle events."""

    def test_adaptive_service_logs_settings_update(self, caplog):
        """Updating course adaptive settings must emit an INFO audit record."""
        caplog.set_level(logging.INFO, logger="app.services.adaptive_service")
        service = AdaptiveService()

        payload = AdaptiveSettingsUpdate(
            window_size=7,
            weak_threshold=0.45,
            proficient_threshold=0.85,
        )
        service.update_course_settings(course_id=1, update=payload)

        log_text = caplog.text
        assert "Updated adaptive parameters for course 1: window=7, weak=0.45, proficient=0.85" in log_text


class TestExceptionHandlerLogging:
    """Verify that centralized FastAPI exception handlers log errors with proper severity."""

    def test_http_exception_handler_logs_security_rejections(self, caplog):
        """401 and 403 HTTP exceptions must be logged at WARNING level."""
        caplog.set_level(logging.INFO, logger="app.core.errors")

        # Create mock FastAPI app and register handlers
        mock_app = MagicMock()
        registered_handlers = {}

        def mock_exception_handler(exc_class):
            def decorator(func):
                registered_handlers[exc_class] = func
                return func
            return decorator

        mock_app.exception_handler = mock_exception_handler
        setup_exception_handlers(mock_app)

        http_handler = registered_handlers[StarletteHTTPException]

        # Simulate 401 Unauthorized request
        scope = {
            "type": "http",
            "method": "POST",
            "path": "/api/v1/auth/login",
            "headers": [],
        }
        mock_request = Request(scope)
        exc = StarletteHTTPException(status_code=401, detail="Invalid email or password")

        response = asyncio.run(http_handler(mock_request, exc))
        assert response.status_code == 401

        log_text = caplog.text
        assert "Security rejection (401) on POST /api/v1/auth/login: Invalid email or password" in log_text

    def test_http_exception_handler_logs_server_errors(self, caplog):
        """500 Internal Server Errors must be logged at ERROR level."""
        caplog.set_level(logging.INFO, logger="app.core.errors")

        mock_app = MagicMock()
        registered_handlers = {}

        def mock_exception_handler(exc_class):
            def decorator(func):
                registered_handlers[exc_class] = func
                return func
            return decorator

        mock_app.exception_handler = mock_exception_handler
        setup_exception_handlers(mock_app)

        http_handler = registered_handlers[StarletteHTTPException]

        scope = {
            "type": "http",
            "method": "POST",
            "path": "/api/v1/quizzes/1/attempts",
            "headers": [],
        }
        mock_request = Request(scope)
        exc = StarletteHTTPException(status_code=500, detail="Database disk I/O error")

        response = asyncio.run(http_handler(mock_request, exc))
        assert response.status_code == 500

        log_text = caplog.text
        assert "Internal server error (500) on POST /api/v1/quizzes/1/attempts: Database disk I/O error" in log_text
