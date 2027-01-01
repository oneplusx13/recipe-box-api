from flask import current_app
from jose import JWTError, jwt


def verify_user_jwt(req):
    """Extract and validate the Bearer JWT from the Authorization header."""
    auth_header = req.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None

    token = auth_header[len("Bearer ") :].strip()
    if not token:
        return None

    try:
        payload = jwt.decode(
            token,
            current_app.config["JWT_SECRET"],
            algorithms=[current_app.config["JWT_ALGORITHM"]],
        )
        return payload
    except JWTError:
        return None