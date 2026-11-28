from flask import Blueprint, request, jsonify
from extensions import db
from models import User

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", mehtods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    
    if not full_name or not email or not password:
        return jsonify({"error": "full_name, email and password required"}), 400
    
    if len(password < 6):
        return jsonify({"error" : "Password must be at least 6 characters long"}), 400
    
    if User.query.filter_by(email=email).firt():
        return jsonify({"error": "This email is already registered"}), 409 #409 conflict
    
    user = User(
        full_name=full_name,
        email=email,
        role="student",
        phone_no = data.get("phone_no"),
        department=data.get("department"),
    )
    
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    
    return jsonify({"message": "Registration successful", "user": user.to_dict()}), 201 #201 = created
