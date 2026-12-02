import re
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
from extensions import db
from models import User
from flask_jwt_extended import create_access_token

register_bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")

@register_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400
    
    if "role" in data and str(data["role"]).strip().lower() != "student":
        return jsonify({"error": "Only student registration is allowed"}), 403

    full_name = str(data.get("full_name") or "").strip()
    email = str(data.get("email") or "").strip().lower()
    password = str(data.get("password") or "")
    phone_no = str(data.get("phone_no") or "").strip() or None
    department = str(data.get("department") or "").strip() or None

    if not full_name or not email or not password:
        return jsonify({"error": "full_name, email and password required"}), 400

    if not EMAIL_RE.fullmatch(email):
        return jsonify({"error": "Invalid email format"}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "This email is already registered"}), 409

    user = User(
        full_name=full_name,
        email=email,
        role="student",
        phone_no=phone_no,
        department=department,
    )
    user.set_password(password)

    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError: # Do requests ek saath aayein to DB ka unique rule bachata hai
        db.session.rollback()
        return jsonify({"error": "Email or phone number already exists"}), 409

    return jsonify({"message": "Registration successful", "user": user.to_dict()}), 201