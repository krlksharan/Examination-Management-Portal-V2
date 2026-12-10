import os
from datetime import datetime
from flask import Blueprint, request, jsonify, send_from_directory
from flask_jwt_extended import get_jwt_identity
from extensions import db
from models import (
    User,
    Examination,
    ExamSlot,
    Booking,
)
from services.auth_utils import role_required
from services.cache import get_cache, set_cache, clear_cache_prefix


student_bp = Blueprint("student", __name__)


def current_student_id():
    return int(get_jwt_identity())


# ==================== STUDENT PROFILE ====================

@student_bp.route("/profile", methods=["GET"])
@role_required("student")
def get_profile():
    student = db.session.get(User, current_student_id())
    if not student:
        return jsonify({"error": "Student not found"}), 404
    return jsonify({
        "user_id": student.user_id,
        "full_name": student.full_name,
        "email": student.email,
        "phone_no": student.phone_no,
        "department": student.department or "",
    }), 200


@student_bp.route("/profile", methods=["PUT"])
@role_required("student")
def update_profile():
    student = db.session.get(User, current_student_id())
    if not student:
        return jsonify({"error": "Student not found"}), 404

    data = request.get_json() or {}
    full_name = (data.get("full_name") or "").strip()
    if full_name:
        student.full_name = full_name
    student.phone_no = (data.get("phone_no") or "").strip() or None
    student.department = (data.get("department") or "").strip() or None

    db.session.commit()
    return jsonify({
        "message": "Profile updated successfully",
        "user": {
            "user_id": student.user_id,
            "full_name": student.full_name,
            "email": student.email,
            "role": student.role,
            "phone_no": student.phone_no,
            "department": student.department,
        },
    }), 200


# ==================== AVAILABLE EXAMS & SLOTS ====================

@student_bp.route("/exams", methods=["GET"])
@role_required("student")
def list_available_exams():
    search = (request.args.get("q") or "").strip().lower()
    student_id = current_student_id()

    cache_key = f"exams:{student_id}:{search}"
    cached_data = get_cache(cache_key)
    if cached_data is not None:
        return jsonify(cached_data), 200

    my_active_bookings = Booking.query.filter(
        Booking.student_id == student_id,
        Booking.status != "cancelled",
    ).all()
    booked_exam_ids = {b.exam_id for b in my_active_bookings}

    exams = Examination.query.order_by(Examination.exam_id.desc()).all()
    result = []

    for ex in exams:
        course_code = ex.course.course_code if ex.course else ""
        course_name = ex.course.course_name if ex.course else ""
        if search and (
            search not in ex.exam_name.lower()
            and search not in course_code.lower()
            and search not in course_name.lower()
        ):
            continue

        slots_data = []
        for s in ex.slots:
            slots_data.append({
                "slot_id": s.slot_id,
                "examiner_name": s.examiner.full_name if s.examiner else "Assigned Examiner",
                "slot_date": s.slot_date.isoformat(),
                "start_time": s.start_time.strftime("%H:%M"),
                "end_time": s.end_time.strftime("%H:%M"),
                "max_capacity": s.max_capacity,
                "available_seats": s.available_seats,
                "status": s.status,
                "meeting_link": s.meeting_link,
            })

        result.append({
            "exam_id": ex.exam_id,
            "course_code": course_code,
            "course_name": course_name,
            "exam_name": ex.exam_name,
            "exam_type": ex.exam_type,
            "duration_minutes": ex.duration_minutes,
            "max_marks": ex.max_marks,
            "status": ex.status,
            "instructions": ex.instructions,
            "already_booked": ex.exam_id in booked_exam_ids,
            "slots": slots_data,
        })

    set_cache(cache_key, result, ttl=60)
    return jsonify(result), 200


# ==================== BOOK / CANCEL SLOT ====================

@student_bp.route("/bookings", methods=["POST"])
@role_required("student")
def book_slot():
    student_id = current_student_id()
    data = request.get_json() or {}
    slot_id = data.get("slot_id")

    if not slot_id:
        return jsonify({"error": "slot_id is required"}), 400

    slot = db.session.get(ExamSlot, int(slot_id))
    if not slot:
        return jsonify({"error": "Examination slot not found"}), 404

    exam = slot.examination
    if exam.status not in ("booking_open", "slot_creation"):
        return jsonify({"error": "Slot booking is currently closed for this examination"}), 400

    if slot.status in ("full", "cancelled", "completed") or slot.available_seats <= 0:
        return jsonify({"error": "This slot is no longer available"}), 400

    existing = Booking.query.filter(
        Booking.student_id == student_id,
        Booking.exam_id == slot.exam_id,
        Booking.status != "cancelled",
    ).first()
    if existing:
        return jsonify({"error": "You have already booked a slot for this examination"}), 400

    booking = Booking(
        student_id=student_id,
        slot_id=slot.slot_id,
        exam_id=slot.exam_id,
        status="booked",
    )
    slot.available_seats -= 1
    if slot.available_seats == 0:
        slot.status = "full"

    db.session.add(booking)
    db.session.commit()
    clear_cache_prefix("exams:")

    return jsonify({"message": "Examination slot booked successfully"}), 201


@student_bp.route("/bookings/<int:booking_id>/cancel", methods=["PATCH"])
@role_required("student")
def cancel_booking(booking_id):
    student_id = current_student_id()
    booking = Booking.query.filter_by(booking_id=booking_id, student_id=student_id).first()
    if not booking:
        return jsonify({"error": "Booking not found"}), 404

    if booking.status != "booked":
        return jsonify({"error": "Only active bookings can be cancelled"}), 400

    booking.status = "cancelled"
    slot = booking.slot
    if slot:
        slot.available_seats += 1
        if slot.status == "full" and slot.available_seats > 0:
            slot.status = "available"

    db.session.commit()
    clear_cache_prefix("exams:")
    return jsonify({"message": "Booking cancelled and seat released"}), 200


# ==================== BOOKING HISTORY & PUBLISHED RESULTS ====================

@student_bp.route("/bookings", methods=["GET"])
@role_required("student")
def list_my_bookings():
    student_id = current_student_id()
    bookings = Booking.query.filter_by(student_id=student_id).order_by(
        Booking.booking_date.desc()
    ).all()

    rows = []
    for b in bookings:
        ex = b.slot.examination if b.slot else None
        ev = b.evaluation
        is_published = bool(ex and ex.results_published and ev)

        rows.append({
            "booking_id": b.booking_id,
            "exam_id": b.exam_id,
            "course_code": ex.course.course_code if ex and ex.course else None,
            "course_name": ex.course.course_name if ex and ex.course else None,
            "exam_name": ex.exam_name if ex else None,
            "exam_type": ex.exam_type if ex else None,
            "max_marks": ex.max_marks if ex else 100,
            "examiner_name": b.slot.examiner.full_name if b.slot and b.slot.examiner else None,
            "slot_date": b.slot.slot_date.isoformat() if b.slot else None,
            "start_time": b.slot.start_time.strftime("%H:%M") if b.slot else None,
            "end_time": b.slot.end_time.strftime("%H:%M") if b.slot else None,
            "meeting_link": b.slot.meeting_link if b.slot else None,
            "status": b.status,
            "results_published": bool(ex and ex.results_published),
            "evaluated": bool(ev),
            "total_marks": ev.total_marks if is_published else None,
            "remarks": ev.remarks if is_published else None,
            "rubric_scores": [
                {
                    "criterion_name": rs.rubric.criterion_name if rs.rubric else "Criterion",
                    "max_marks": rs.rubric.max_marks if rs.rubric else 0,
                    "marks_awarded": rs.marks_awarded,
                }
                for rs in (ev.rubric_scores if is_published else [])
            ],
        })

    return jsonify(rows), 200


# ==================== CSV EXPORT (CELERY) ====================

@student_bp.route("/export-csv", methods=["POST"])
@role_required("student")
def trigger_csv_export():
    from tasks import export_student_bookings_csv
    student_id = current_student_id()
    task = export_student_bookings_csv.delay(student_id)
    return jsonify({"task_id": task.id, "message": "CSV export started"}), 202


@student_bp.route("/export-csv/<task_id>", methods=["GET"])
@role_required("student")
def check_csv_export(task_id):
    from tasks import export_student_bookings_csv
    task = export_student_bookings_csv.AsyncResult(task_id)
    if task.state == "SUCCESS":
        return jsonify({"status": "ready", "filename": task.result}), 200
    if task.state == "FAILURE":
        return jsonify({"status": "failed"}), 500
    return jsonify({"status": "processing"}), 200


@student_bp.route("/download-csv/<filename>", methods=["GET"])
@role_required("student")
def download_csv(filename):
    from tasks import EXPORT_DIR
    safe_name = os.path.basename(filename)
    return send_from_directory(EXPORT_DIR, safe_name, as_attachment=True)
