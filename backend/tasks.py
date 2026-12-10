import os
import csv
from datetime import date, timedelta
from celery_app import celery
from extensions import db
from models import User, Examination, ExamSlot, Booking, Evaluation

EXPORT_DIR = os.path.join(os.path.dirname(__file__), "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)


@celery.task(name="tasks.send_daily_exam_reminders")
def send_daily_exam_reminders():
    tomorrow = date.today() + timedelta(days=1)
    slots = ExamSlot.query.filter_by(slot_date=tomorrow).all()

    sent_count = 0
    for s in slots:
        for b in s.bookings:
            if b.status == "booked" and b.student:
                print(
                    f"[Reminder] To: {b.student.email} | Exam: {s.examination.exam_name} "
                    f"on {s.slot_date} at {s.start_time.strftime('%H:%M')}"
                )
                sent_count += 1

    return f"Sent {sent_count} reminders for {tomorrow}"


@celery.task(name="tasks.generate_monthly_report")
def generate_monthly_report():
    total_exams = Examination.query.count()
    total_bookings = Booking.query.filter(Booking.status != "cancelled").count()
    total_evaluated = Evaluation.query.count()

    report_path = os.path.join(EXPORT_DIR, f"monthly_report_{date.today().isoformat()}.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"Monthly Examination Report ({date.today().isoformat()})\n")
        f.write("-" * 45 + "\n")
        f.write(f"Total Examinations: {total_exams}\n")
        f.write(f"Active Bookings: {total_bookings}\n")
        f.write(f"Evaluated Submissions: {total_evaluated}\n")

    return report_path


@celery.task(name="tasks.export_student_bookings_csv")
def export_student_bookings_csv(student_id):
    student = db.session.get(User, student_id)
    bookings = Booking.query.filter_by(student_id=student_id).order_by(
        Booking.booking_date.desc()
    ).all()

    raw_name = student.full_name.strip() if student and student.full_name else f"student_{student_id}"
    safe_name = "_".join(raw_name.lower().split())

    filename = f"bookings_{safe_name}_{date.today().isoformat()}.csv"
    filepath = os.path.join(EXPORT_DIR, filename)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Booking ID", "Course", "Exam", "Date", "Time", "Status", "Marks"])
        for b in bookings:
            ex = b.slot.examination if b.slot else None
            ev = b.evaluation
            marks = ev.total_marks if (ex and ex.results_published and ev) else "-"
            writer.writerow([
                b.booking_id,
                ex.course.course_code if ex and ex.course else "",
                ex.exam_name if ex else "",
                b.slot.slot_date.isoformat() if b.slot else "",
                b.slot.start_time.strftime("%H:%M") if b.slot else "",
                b.status,
                marks,
            ])

    return filename
