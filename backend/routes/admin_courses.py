from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from extensions import db
from models import Course
from services.auth_utils import role_required

admin_course_bp = Blueprint("admin_courses", __name__)


def is_admn():
    claims = get_jwt()
    return claims.get("role") == "admin"


@admin_course_bp.route("/courses", methods=["GET"])
@role_required("admin")
def get_user():    
    courses = Course.query.order_by(Course.created_at.desc()).all()
    return jsonify([c.to_dict() for c in courses]),200

@admin_course_bp.route("/courses", methods=["POST"])
@role_required("admin")
def get_courses():
    courses = Course.query.order_by(Course.created_at.desc()).all()
    return jsonify([c.to_dict() for c in courses]), 200

@admin_course_bp.route("/courses", methods=["POST"])
@role_required("admin")

def create_course():
    data = request.get_json() or {}
    course_code = (data.get("course_code") or "").strip().upper()
    course_name = (data.get("course_name") or "").strip()
    description = (data.get("description") or "").strip() or None
    
    if not course_code or not course_name:
        return jsonify({"error": "course_code and course_name are required"}), 400
    
    if Course.query.filter_by(course_code=course_code).first():
        return jsonify({"error": "Course code already exists"}), 400
    
    course = Course(
        course_code=course_code,
        course_name=course_name,
        description=description,
    )
    
    db.session.add(course)
    db.session.commit()
    
    return jsonify({"message": "Course created", "course" : course.to_dict()}), 201

@admin_course_bp.route("/courses/<int:course_id>", methods=["PUT"])

@role_required("admin")

def update_course(course_id):
    course = Course.query.get_or_404(course_id)
    data = request.get_json() or {}
    
    
    if "course_name" in data and data["course_name"].strip():
        course.course_name = data["course_name"].strip()
        
    if "description" in data:
        course.description = (data["description"] or "").strip() or None
    if "status" in data and data["status"] in ("active", "inactive"):
        course.status = data["status"]
        
    db.session.commit()
    
    return jsonify({"message": "Course updated", "course": course.to_dict()}), 200


@admin_course_bp.route("/courses/<int:course_id>", methods=["DELETE"])

@role_required("admin")
def delete_course(course_id):
    course = Course.query.get_or_404(course_id)
    if course.examinations:
        return jsonify({"error": "Cannot delete course with existing examinations"}), 400
    
    db.session.delete(course)
    db.session.commit()
    return jsonify({"message": "Course deleted"}), 200