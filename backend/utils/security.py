# backend/utils/security.py

import bcrypt
from functools import wraps
from typing import Callable, Iterable, List, Optional, Any, Dict
from flask import jsonify
from flask_jwt_extended import get_jwt_identity

# -------------------------
# Password helpers
# -------------------------
def hash_password(password: str) -> str:
    """
    Hash a plain text password using bcrypt and return the hash as a UTF-8 string.
    """
    if password is None:
        raise ValueError("Password must not be None")
    # gensalt() returns a bytes salt, hashpw returns bytes
    hashed_bytes = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    return hashed_bytes.decode("utf-8")


def check_password(password: str, hashed: str) -> bool:
    """
    Verify a plain password against a bcrypt hash.
    Returns True if match, False otherwise.
    """
    if password is None or hashed is None:
        return False
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    except (ValueError, TypeError):
        # Invalid salt or bad hash format
        return False


# -------------------------
# Role-based decorator
# -------------------------
def role_required(allowed_roles: Iterable[str]) -> Callable:
    """
    Decorator factory that returns a decorator enforcing that the JWT identity
    contains a role which is among allowed_roles.

    Usage:
        @jwt_required()
        @role_required(['admin','lecturer'])
        def some_route():
            ...
    """
    allowed = set(r.lower() for r in allowed_roles)

    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*args, **kwargs):
            identity: Optional[Dict[str, Any]] = get_jwt_identity()
            # identity is expected to be a dict like {"id": user.id, "role": "admin"}
            if not identity or not isinstance(identity, dict):
                return jsonify({"error": "Missing or invalid JWT identity"}), 401

            role = identity.get("role")
            if not role:
                return jsonify({"error": "Role not found in token"}), 403

            if role.lower() not in allowed:
                return jsonify({"error": "Insufficient role permissions"}), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator