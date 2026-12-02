from functools import wraps
from flask import jsonify
from flask_jwt_extended import (verify_jwt_in_request,
                                get_jwt_identity,
                                get_jwt)
from extensions import db
from models import User

def role_required(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()

            if claims.get("role") not in allowed_roles:
                return jsonify({"error": "You do not have permissions to access this resource"}), 403
            
            user = db.session.get(User, int(get_jwt_identity()))
            
            if not user or not user.is_active:
                return jsonify({
                    "error": "Your account is inactive"
                }), 403
                
                return fn(*args, **kwargs)
            return wrapper
        return decorator