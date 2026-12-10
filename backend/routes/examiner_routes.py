from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from extensions import db
from models import (
    ExaminerDuty,
    Examination,
    ExamSlot,
    Booking,
    Rubric,
    Evaluation,
    RubricScore,
)
from services.auth_utils import role_required

examiner_bp = Blueprint("examiner", __name__)


def current_examiner_id():
    return int(get_jwt_identity())


# ==================== ASSIGNED EXAMS ====================

@examiner_bp.route("/assigned-exams", methods=["GET"])
@role_required("examiner")
def get_assigned_exams():
    examiner_id = current_examiner_id()
    duties = ExaminerDuty.query.filter_by(examiner_id=examiner_id).all()
    exams = []
    for d in duties:
        ex = d.examination
        if ex:
            exams.append({
                "exam_id": ex.exam_id,
                "course_code": ex.course.course_code if ex.course else None,
                "course_name": ex.course.course_name if ex.course else None,
                "exam_name": ex.exam_name,
                "exam_type": ex.exam_type,
                "duration_minutes": ex.duration_minutes,
                "max_marks": ex.max_marks,
                "status": ex.status,
                "instructions": ex.instructions,
                "rubrics": [
                    {
                        "rubric_id": r.rubric_id,
                        "criterion_name": r.criterion_name,
                        "max_marks": r.max_marks,
                        "description": r.description,
                    }
                    for r in ex.rubrics
                ],
            })
    return jsonify(exams), 200


# ==================== EXAM SLOTS ====================

@examiner_bp.route("/slots", methods=["GET"])
@role_required("examiner")
def list_my_slots():
    examiner_id = current_examiner_id()
    slots = ExamSlot.query.filter_by(examiner_id=examiner_id).order_by(
        ExamSlot.slot_date.asc(), ExamSlot.start_time.asc()
    ).all()

    result = []
    for s in slots:
        result.append({
            "slot_id": s.slot_id,
            "exam_id": s.exam_id,
            "exam_name": s.examination.exam_name if s.examination else None,
            "course_code": s.examination.course.course_code if s.examination and s.examination.course else None,
            "slot_date": s.slot_date.isoformat(),
            "start_time": s.start_time.strftime("%H:%M"),
            "end_time": s.end_time.strftime("%H:%M"),
            "max_capacity": s.max_capacity,
            "available_seats": s.available_seats,
            "status": s.status,
            "meeting_link": s.meeting_link,
        })
    return jsonify(result), 200


@examiner_bp.route("/slots", methods=["POST"])
@role_required("examiner")
def create_slot():
    examiner_id = current_examiner_id()
    data = request.get_json() or {}

    exam_id = data.get("exam_id")
    slot_date_str = (data.get("slot_date") or "").strip()
    start_time_str = (data.get("start_time") or "").strip()
    end_time_str = (data.get("end_time") or "").strip()
    max_capacity = int(data.get("max_capacity") or 1)
    meeting_link = (data.get("meeting_link") or "").strip() or None

    if not exam_id or not slot_date_str or not start_time_str or not end_time_str:
        return jsonify({"error": "exam_id, slot_date, start_time, and end_time are required"}), 400

    duty = ExaminerDuty.query.filter_by(exam_id=int(exam_id), examiner_id=examiner_id).first()
    if not duty:
        return jsonify({"error": "You are not assigned to this examination"}), 403

    try:
        slot_date = datetime.strptime(slot_date_str, "%Y-%m-%d").date()
        start_time = datetime.strptime(start_time_str, "%H:%M").time()
        end_time = datetime.strptime(end_time_str, "%H:%M").time()
    except ValueError:
        return jsonify({"error": "Invalid date or time format"}), 400

    if end_time <= start_time:
        return jsonify({"error": "End time must be after start time"}), 400

    slot = ExamSlot(
        exam_id=int(exam_id),
        examiner_id=examiner_id,
        slot_date=slot_date,
        start_time=start_time,
        end_time=end_time,
        max_capacity=max_capacity,
        available_seats=max_capacity,
        meeting_link=meeting_link,
    )
    db.session.add(slot)
    db.session.commit()
    return jsonify({"message": "Exam slot created"}), 201


@examiner_bp.route("/slots/<int:slot_id>", methods=["DELETE"])
@role_required("examiner")
def delete_slot(slot_id):
    examiner_id = current_examiner_id()
    slot = ExamSlot.query.filter_by(slot_id=slot_id, examiner_id=examiner_id).first()
    if not slot:
        return jsonify({"error": "Slot not found"}), 404

    if slot.bookings:
        return jsonify({"error": "Cannot delete slot with active student bookings"}), 400

    db.session.delete(slot)
    db.session.commit()
    return jsonify({"message": "Slot deleted"}), 200


@examiner_bp.route("/slots/<int:slot_id>", methods=["PUT"])
@role_required("examiner")
def update_slot(slot_id):
    examiner_id = current_examiner_id()
    slot = ExamSlot.query.filter_by(slot_id=slot_id, examiner_id=examiner_id).first()
    if not slot:
        return jsonify({"error": "Slot not found"}), 404

    if slot.available_seats < slot.max_capacity:
        return jsonify({"error": "Cannot edit slot after students have booked it"}), 400

    data = request.get_json() or {}
    try:
        if data.get("slot_date"):
            slot.slot_date = datetime.strptime(data["slot_date"], "%Y-%m-%d").date()
        if data.get("start_time"):
            slot.start_time = datetime.strptime(data["start_time"], "%H:%M").time()
        if data.get("end_time"):
            slot.end_time = datetime.strptime(data["end_time"], "%H:%M").time()
    except ValueError:
        return jsonify({"error": "Invalid date or time format"}), 400

    if slot.end_time <= slot.start_time:
        return jsonify({"error": "End time must be after start time"}), 400

    if data.get("max_capacity") is not None:
        new_cap = int(data["max_capacity"])
        if new_cap < 1:
            return jsonify({"error": "Capacity must be at least 1"}), 400
        slot.max_capacity = new_cap
        slot.available_seats = new_cap

    if "meeting_link" in data:
        slot.meeting_link = (data.get("meeting_link") or "").strip() or None

    db.session.commit()
    return jsonify({"message": "Exam slot updated successfully"}), 200



# ==================== BOOKED STUDENTS & EVALUATIONS ====================

@examiner_bp.route("/bookings", methods=["GET"])
@role_required("examiner")
def list_booked_students():
    examiner_id = current_examiner_id()
    slots = ExamSlot.query.filter_by(examiner_id=examiner_id).all()
    slot_ids = [s.slot_id for s in slots]

    if not slot_ids:
        return jsonify([]), 200

    bookings = Booking.query.filter(
        Booking.slot_id.in_(slot_ids),
        Booking.status != "cancelled",
    ).order_by(Booking.booking_date.asc()).all()

    rows = []
    for b in bookings:
        ex = b.slot.examination
        ev = b.evaluation
        rows.append({
            "booking_id": b.booking_id,
            "exam_id": b.exam_id,
            "exam_name": ex.exam_name if ex else None,
            "course_code": ex.course.course_code if ex and ex.course else None,
            "max_marks": ex.max_marks if ex else 100,
            "student_id": b.student_id,
            "student_name": b.student.full_name if b.student else None,
            "student_email": b.student.email if b.student else None,
            "slot_date": b.slot.slot_date.isoformat(),
            "start_time": b.slot.start_time.strftime("%H:%M"),
            "end_time": b.slot.end_time.strftime("%H:%M"),
            "booking_status": b.status,
            "evaluated": bool(ev),
            "total_marks": ev.total_marks if ev else None,
            "remarks": ev.remarks if ev else "",
            "rubrics": [
                {
                    "rubric_id": r.rubric_id,
                    "criterion_name": r.criterion_name,
                    "max_marks": r.max_marks,
                }
                for r in (ex.rubrics if ex else [])
            ],
        })
    return jsonify(rows), 200


@examiner_bp.route("/evaluations", methods=["POST"])
@role_required("examiner")
def submit_evaluation():
    examiner_id = current_examiner_id()
    data = request.get_json() or {}
    booking_id = data.get("booking_id")
    scores = data.get("scores") or []  # [{"rubric_id": 1, "marks_awarded": 15, "remarks": ""}]
    overall_remarks = (data.get("remarks") or "").strip() or None
    direct_total = data.get("total_marks")

    if not booking_id:
        return jsonify({"error": "booking_id is required"}), 400

    booking = db.session.get(Booking, int(booking_id))
    if not booking or booking.slot.examiner_id != examiner_id:
        return jsonify({"error": "Booking not found or unauthorized"}), 404

    exam = booking.slot.examination
    rubrics = exam.rubrics if exam else []

    total_marks = 0.0
    validated_scores = []

    if rubrics:
        rubric_map = {r.rubric_id: r for r in rubrics}
        for item in scores:
            rid = int(item.get("rubric_id"))
            if rid not in rubric_map:
                continue
            r_obj = rubric_map[rid]
            marks = float(item.get("marks_awarded") or 0)
            if marks < 0 or marks > r_obj.max_marks:
                return jsonify({
                    "error": f"Marks for '{r_obj.criterion_name}' must be between 0 and {r_obj.max_marks}"
                }), 400
            total_marks += marks
            validated_scores.append((rid, marks, (item.get("remarks") or "").strip() or None))
    else:
        total_marks = float(direct_total or 0)
        if total_marks < 0 or total_marks > exam.max_marks:
            return jsonify({"error": f"Total marks must be between 0 and {exam.max_marks}"}), 400

    evaluation = booking.evaluation
    if not evaluation:
        evaluation = Evaluation(
            booking_id=booking.booking_id,
            student_id=booking.student_id,
            examiner_id=examiner_id,
            exam_id=booking.exam_id,
            total_marks=total_marks,
            remarks=overall_remarks,
            status="evaluated",
        )
        db.session.add(evaluation)
        db.session.flush()
    else:
        evaluation.total_marks = total_marks
        evaluation.remarks = overall_remarks
        evaluation.status = "evaluated"
        RubricScore.query.filter_by(evaluation_id=evaluation.evaluation_id).delete()

    for rid, marks, r_rem in validated_scores:
        db.session.add(RubricScore(
            evaluation_id=evaluation.evaluation_id,
            rubric_id=rid,
            marks_awarded=marks,
            remarks=r_rem,
        ))

    booking.status = "completed"
    db.session.commit()
    return jsonify({"message": "Evaluation saved successfully", "total_marks": total_marks}), 201
