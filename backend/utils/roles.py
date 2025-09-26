from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from flask import jsonify

def role_required(allowed_roles):
    """
    Decorator to protect routes based on user role.
    Usage:
        @role_required(['admin'])
        def some_route():
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Ensure JWT is present
            verify_jwt_in_request()
            identity = get_jwt_identity()
            user_role = identity.get("role")
            
            if user_role not in allowed_roles:
                return jsonify({"error": "Access forbidden: insufficient privileges"}), 403
            return func(*args, **kwargs)
        return wrapper
    return decorator