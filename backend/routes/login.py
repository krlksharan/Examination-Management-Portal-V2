from flask import request, jsonify, Blueprint
from flask_jwt_extended import create_access_token
from models import User

login_bp = Blueprint("login", __name__)

@login_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400
    
    
    email = str(data.get("email") or "").strip().lower()
    password = str(data.get("password") or "")
    
    if not email or not password:
        return jsonify({
            "error": "email and password are required"
        }), 400
        
    user = User.query.filter_by(email=email).first()
    
    if not user or not user.check_password(password):
        return jsonify({
            "error" : "Invalid email or password"
        }), 401
        
    if not user.is_active:
        return jsonify({
            "error": "Your account is inactive"
        }), 403
        
    access_token = create_access_token(
        identity=str(user.user_id),
        additional_claims={"role": user.role},
    )
        
    return jsonify({
        "message" : "Login succesful",
        "access_token" : access_token,
        "user": user.to_dict(),
    }), 200