import hmac
import os
from typing import Any, Optional

from flask import Request, current_app
from jose import JWTError, jwt


def verify_internal_token(req: Request) -> bool:
    """Return True if the request's X-Internal-Token matches INTERNAL_SERVICE_TOKEN."""
    expected = current_app.config.get("INTERNAL_SERVICE_TOKEN") or os.environ.get(
        "INTERNAL_SERVICE_TOKEN"
    )
    if not expected:
        return False

    provided = req.headers.get("X-Internal-Token")
    if not provided:
        return False

    return hmac.compare_digest(provided, expected)


def verify_user_jwt(req: Request) -> Optional[dict[str, Any]]:
    """Decode and validate the Bearer JWT from Authorization.

    Returns the decoded payload dict on success, or None if missing/invalid/expired.
    """
    auth_header = req.headers.get("Authorization", "")
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None

    token = parts[1]
    secret = current_app.config.get("JWT_SECRET") or os.environ.get("JWT_SECRET")
    algorithm = current_app.config.get("JWT_ALGORITHM", "HS256")
    if not secret:
        return None

    try:
        payload = jwt.decode(token, secret, algorithms=[algorithm])
    except JWTError:
        return None

    return payload