"""Authentication and authorization utilities (AdaptLearn Core).

Requirements Traceability:
- NFR-03: Salted bcrypt password storage and verification.
- NFR-04: Cryptographically signed JWT tokens with expiration validation.
- NFR-05: Server-side access control for protected endpoints.
- NFR-06: Privacy — student can only access own data; instructors can access their courses.
- Decision D5: Password bounds and secure hashing constraints.
"""
import re
from collections.abc import Callable
from dataclasses import dataclass, field

import jwt
from fastapi import Depends, Header, HTTPException, status

from app.core.config import settings
from app.core.security import decode_access_token
from app.repositories.user_repository import get_user_repository


@dataclass
class CurrentUser:
    """Represents the authenticated principal making the request."""
    user_id: int
    role: str  # 'student' or 'instructor'
    enrolled_course_ids: set[int] = field(default_factory=set)
    owned_course_ids: set[int] = field(default_factory=set)


# Legacy development token regex matching format: Bearer token-<id>-<role>
TOKEN_PATTERN = re.compile(r"^Bearer\s+token-(\d+)-(student|instructor)$", re.IGNORECASE)


def _unauthorized(detail: str) -> HTTPException:
    """Build the standard 401 response used by every authentication failure."""
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def _extract_bearer_token(authorization: str | None) -> tuple[str, str]:
    """Validate the header shape and return (normalised header, raw token).

    Raises:
        HTTPException(401): If the header is missing, not a Bearer scheme, or has no token.
    """
    if not authorization:
        raise _unauthorized("Authentication required: missing Authorization header")

    auth_str = authorization.strip()
    if not auth_str.lower().startswith("bearer "):
        raise _unauthorized("Invalid authentication token format. Expected Bearer scheme")

    raw_token = auth_str[7:].strip()
    if not raw_token:
        raise _unauthorized("Authentication required: empty bearer token")

    return auth_str, raw_token


def _ensure_role_matches(user, role: str) -> None:
    """Reject the request when the token's role claim differs from the stored account role."""
    if user.role.lower() != role:
        raise _unauthorized("Token role claim does not match user account")


def _load_active_user(user_repo, user_id: int, role: str) -> CurrentUser:
    """Verify a token's user id and role against the persisted user repository (Requirement 5)."""
    user = user_repo.get_by_id(user_id)
    if user is None:
        raise _unauthorized("User account not found or credentials invalid")
    _ensure_role_matches(user, role)
    return CurrentUser(user_id=user.id, role=user.role)


def _decode_jwt_user(raw_token: str, user_repo) -> CurrentUser:
    """Decode a signed JWT (NFR-04) and resolve it to a persisted user.

    Raises:
        jwt.InvalidTokenError (and subclasses): If the token is not a valid signed JWT.
        HTTPException(401): If required claims are missing or the user does not match.
    """
    payload = decode_access_token(raw_token)
    user_id_str = payload.get("sub")
    token_role = payload.get("role")

    if not user_id_str or not token_role:
        raise _unauthorized("Authentication token missing required claims (sub, role)")

    return _load_active_user(user_repo, int(user_id_str), token_role.lower())


def _dev_tokens_enabled() -> bool:
    """Return True only when legacy dev tokens are allowed in the current environment."""
    return settings.ALLOW_DEV_TOKENS and settings.ENVIRONMENT in ("development", "test", "testing")


def _resolve_dev_token_user(auth_str: str, user_repo) -> CurrentUser | None:
    """Resolve a legacy 'Bearer token-<id>-<role>' header, or return None if it does not match.

    Raises:
        HTTPException(401): If the pattern matches but the account is missing or the role differs.
    """
    match = TOKEN_PATTERN.match(auth_str)
    if not match:
        return None

    dev_id = int(match.group(1))
    dev_role = match.group(2).lower()

    # Validate against repository; seed if absent for development convenience
    user = user_repo.get_by_id(dev_id)
    if user is None and dev_id in (1, 2, 101):
        user_repo.seed_default_users()
        user = user_repo.get_by_id(dev_id)

    if user is None:
        raise _unauthorized("Development token references nonexistent user account")

    _ensure_role_matches(user, dev_role)
    return CurrentUser(user_id=dev_id, role=dev_role)


def get_current_user(
    authorization: str | None = Header(None, description="Bearer <jwt_token> or Bearer token-<user_id>-<role>"),
) -> CurrentUser:
    """Extract and authenticate the user principal from the Authorization header.

    Validates cryptographically signed JWTs with expiration per NFR-04.
    In development environments, supports structured fallback tokens if enabled.

    Raises:
        HTTPException(401): If header is missing, malformed, expired, invalid signature,
                            or user account cannot be verified in repository.
    """
    auth_str, raw_token = _extract_bearer_token(authorization)
    user_repo = get_user_repository()

    # Step 1: Attempt to decode and validate as signed JWT (NFR-04)
    try:
        return _decode_jwt_user(raw_token, user_repo)
    except jwt.ExpiredSignatureError as err:
        raise _unauthorized("Authentication token has expired") from err
    except jwt.InvalidSignatureError as err:
        raise _unauthorized("Invalid authentication token signature") from err
    except jwt.InvalidTokenError as exc:
        # Step 2: In development environment, allow structured dev token fallback if enabled
        if _dev_tokens_enabled():
            dev_user = _resolve_dev_token_user(auth_str, user_repo)
            if dev_user is not None:
                return dev_user

        raise _unauthorized("Invalid authentication token format or claims") from exc


def require_role(allowed_roles: list[str] | str) -> Callable[[CurrentUser], CurrentUser]:
    """Dependency factory enforcing server-side role-based access control (FR-03, NFR-05)."""
    roles_list = [allowed_roles] if isinstance(allowed_roles, str) else allowed_roles
    allowed_set = {r.strip().lower() for r in roles_list}

    def role_checker(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if current_user.role.lower() not in allowed_set:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden: requires role '{', '.join(roles_list)}'",
            )
        return current_user

    return role_checker


# Reusable pre-configured role dependencies
require_instructor = require_role(["instructor"])
require_student = require_role(["student"])
