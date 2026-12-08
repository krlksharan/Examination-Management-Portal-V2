from datetime import datetime
from flask import Blueprint, request, jsonify
from extensions import db
from models import (
    Course,
    Examination,
    Rubric,
    User,
    ExaminerProfile,
    ExaminerDuty,
    Booking,
    Evaluation,
)
from services.auth_utils import role_required

admin_exam_bp = Blueprint("admin_exams", __name__)


def parse_dt(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def exam_to_dict(exam):
    return {
        "exam_id": exam.exam_id,
        "course_id": exam.course_id,
        "course_code": exam.course.course_code if exam.course else None,
        "course_name": exam.course.course_name if exam.course else None,
        "exam_name": exam.exam_name,
        "exam_type": exam.exam_type,
        "duration_minutes": exam.duration_minutes,
        "max_marks": exam.max_marks,
        "status": exam.status,
        "instructions": exam.instructions,
        "results_published": exam.results_published,
        "created_at": exam.created_at.isoformat() if exam.created_at else None,
    }


def rubric_to_dict(rubric):
    return {
        "rubric_id": rubric.rubric_id,
        "exam_id": rubric.exam_id,
        "criterion_name": rubric.criterion_name,
        "max_marks": rubric.max_marks,
        "weightage": rubric.weightage,
        "description": rubric.description,
    }


# ==================== EXAMINATIONS ====================

@admin_exam_bp.route("/examinations", methods=["GET"])
@role_required("admin")
def list_examinations():
    exams = Examination.query.order_by(Examination.created_at.desc()).all()
    return jsonify([exam_to_dict(e) for e in exams]), 200


@admin_exam_bp.route("/examinations", methods=["POST"])
@role_required("admin")
def create_examination():
    data = request.get_json() or {}
    course_id = data.get("course_id")
    exam_name = (data.get("exam_name") or "").strip()
    exam_type = (data.get("exam_type") or "viva").strip().lower()
    duration_minutes = int(data.get("duration_minutes") or 15)
    max_marks = int(data.get("max_marks") or 100)
    instructions = (data.get("instructions") or "").strip() or None
    status = (data.get("status") or "draft").strip()

    if not course_id or not exam_name:
        return jsonify({"error": "course_id and exam_name are required"}), 400

    course = db.session.get(Course, int(course_id))
    if not course:
        return jsonify({"error": "Selected course not found"}), 404

    exam = Examination(
        course_id=course.course_id,
        exam_name=exam_name,
        exam_type=exam_type,
        duration_minutes=duration_minutes,
        max_marks=max_marks,
        slot_creation_start=parse_dt(data.get("slot_creation_start")),
        slot_creation_end=parse_dt(data.get("slot_creation_end")),
        booking_start=parse_dt(data.get("booking_start")),
        booking_end=parse_dt(data.get("booking_end")),
        status=status,
        instructions=instructions,
    )
    db.session.add(exam)
    db.session.commit()
    return jsonify({"message": "Examination created", "examination": exam_to_dict(exam)}), 201


@admin_exam_bp.route("/examinations/<int:exam_id>/status", methods=["PUT"])
@role_required("admin")
def update_examination_status(exam_id):
    exam = db.session.get(Examination, exam_id)
    if not exam:
        return jsonify({"error": "Examination not found"}), 404

    data = request.get_json() or {}
    new_status = (data.get("status") or "").strip()
    allowed = ("draft", "slot_creation", "booking_open", "closed", "completed")
    if new_status not in allowed:
        return jsonify({"error": f"Status must be one of {allowed}"}), 400

    exam.status = new_status
    db.session.commit()
    return jsonify({"message": "Examination status updated", "examination": exam_to_dict(exam)}), 200


@admin_exam_bp.route("/examinations/<int:exam_id>", methods=["DELETE"])
@role_required("admin")
def delete_examination(exam_id):
    exam = db.session.get(Examination, exam_id)
    if not exam:
        return jsonify({"error": "Examination not found"}), 404

    db.session.delete(exam)
    db.session.commit()
    return jsonify({"message": "Examination deleted"}), 200


# ==================== RUBRICS ====================

@admin_exam_bp.route("/examinations/<int:exam_id>/rubrics", methods=["GET"])
@role_required("admin")
def list_rubrics(exam_id):
    rubrics = Rubric.query.filter_by(exam_id=exam_id).all()
    return jsonify([rubric_to_dict(r) for r in rubrics]), 200


@admin_exam_bp.route("/examinations/<int:exam_id>/rubrics", methods=["POST"])
@role_required("admin")
def create_rubric(exam_id):
    exam = db.session.get(Examination, exam_id)
    if not exam:
        return jsonify({"error": "Examination not found"}), 404

    data = request.get_json() or {}
    criterion_name = (data.get("criterion_name") or "").strip()
    max_marks = int(data.get("max_marks") or 0)
    weightage = float(data.get("weightage") or 1.0)
    description = (data.get("description") or "").strip() or None

    if not criterion_name or max_marks <= 0:
        return jsonify({"error": "criterion_name and positive max_marks are required"}), 400

    rubric = Rubric(
        exam_id=exam_id,
        criterion_name=criterion_name,
        max_marks=max_marks,
        weightage=weightage,
        description=description,
    )
    db.session.add(rubric)
    db.session.commit()
    return jsonify({"message": "Rubric criterion added", "rubric": rubric_to_dict(rubric)}), 201


@admin_exam_bp.route("/rubrics/<int:rubric_id>", methods=["DELETE"])
@role_required("admin")
def delete_rubric(rubric_id):
    rubric = db.session.get(Rubric, rubric_id)
    if not rubric:
        return jsonify({"error": "Rubric not found"}), 404

    db.session.delete(rubric)
    db.session.commit()
    return jsonify({"message": "Rubric deleted"}), 200


# ==================== EXAMINERS & DUTY ASSIGNMENT ====================

@admin_exam_bp.route("/examiners", methods=["GET"])
@role_required("admin")
def list_examiners():
    examiners = User.query.filter_by(role="examiner").order_by(User.created_at.desc()).all()
    result = []
    for u in examiners:
        result.append({
            "user_id": u.user_id,
            "full_name": u.full_name,
            "email": u.email,
            "department": u.department,
            "designation": u.examiner_profile.designation if u.examiner_profile else None,
            "is_active": u.is_active,
        })
    return jsonify(result), 200


@admin_exam_bp.route("/examiners", methods=["POST"])
@role_required("admin")
def create_examiner():
    data = request.get_json() or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = str(data.get("password") or "")
    department = (data.get("department") or "").strip() or None
    designation = (data.get("designation") or "").strip() or "Examiner"

    if not full_name or not email or len(password) < 6:
        return jsonify({"error": "full_name, email, and password (min 6 chars) are required"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already exists"}), 409

    user = User(
        full_name=full_name,
        email=email,
        role="examiner",
        department=department,
    )
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    profile = ExaminerProfile(user_id=user.user_id, designation=designation)
    db.session.add(profile)
    db.session.commit()
    return jsonify({"message": "Examiner account created"}), 201


@admin_exam_bp.route("/duties", methods=["GET"])
@role_required("admin")
def list_duties():
    duties = ExaminerDuty.query.order_by(ExaminerDuty.assigned_at.desc()).all()
    result = []
    for d in duties:
        result.append({
            "duty_id": d.duty_id,
            "exam_id": d.exam_id,
            "exam_name": d.examination.exam_name if d.examination else None,
            "examiner_id": d.examiner_id,
            "examiner_name": d.examiner.full_name if d.examiner else None,
            "examiner_email": d.examiner.email if d.examiner else None,
        })
    return jsonify(result), 200


@admin_exam_bp.route("/duties", methods=["POST"])
@role_required("admin")
def assign_duty():
    data = request.get_json() or {}
    exam_id = data.get("exam_id")
    examiner_id = data.get("examiner_id")

    if not exam_id or not examiner_id:
        return jsonify({"error": "exam_id and examiner_id are required"}), 400

    existing = ExaminerDuty.query.filter_by(exam_id=int(exam_id), examiner_id=int(examiner_id)).first()
    if existing:
        return jsonify({"error": "Examiner is already assigned to this examination"}), 409

    duty = ExaminerDuty(exam_id=int(exam_id), examiner_id=int(examiner_id))
    db.session.add(duty)
    db.session.commit()
    return jsonify({"message": "Examiner assigned to examination"}), 201


@admin_exam_bp.route("/duties/<int:duty_id>", methods=["DELETE"])
@role_required("admin")
def remove_duty(duty_id):
    duty = db.session.get(ExaminerDuty, duty_id)
    if not duty:
        return jsonify({"error": "Duty record not found"}), 404

    db.session.delete(duty)
    db.session.commit()
    return jsonify({"message": "Examiner duty removed"}), 200


# ==================== BOOKINGS & RESULTS PUBLISH ====================

@admin_exam_bp.route("/results-overview", methods=["GET"])
@role_required("admin")
def results_overview():
    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    rows = []
    for b in bookings:
        ev = b.evaluation
        rows.append({
            "booking_id": b.booking_id,
            "exam_id": b.exam_id,
            "exam_name": b.slot.examination.exam_name if b.slot and b.slot.examination else None,
            "student_name": b.student.full_name if b.student else None,
            "student_email": b.student.email if b.student else None,
            "slot_date": b.slot.slot_date.isoformat() if b.slot else None,
            "booking_status": b.status,
            "evaluated": bool(ev),
            "total_marks": ev.total_marks if ev else None,
            "evaluation_status": ev.status if ev else "pending",
        })
    return jsonify(rows), 200


@admin_exam_bp.route("/examinations/<int:exam_id>/publish-results", methods=["POST"])
@role_required("admin")
def publish_results(exam_id):
    exam = db.session.get(Examination, exam_id)
    if not exam:
        return jsonify({"error": "Examination not found"}), 404

    exam.results_published = True
    exam.status = "completed"
    evaluations = Evaluation.query.filter_by(exam_id=exam_id).all()
    for ev in evaluations:
        ev.status = "published"

    db.session.commit()
    return jsonify({"message": f"Results published for {exam.exam_name}"}), 200
