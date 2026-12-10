import os
import csv
import json
import urllib.request
from datetime import date, timedelta
from sqlalchemy import func
from celery_app import celery
from extensions import db
from models import User, Examination, ExamSlot, Booking, Evaluation, ExaminerDuty

EXPORT_DIR = os.path.join(os.path.dirname(__file__), "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)


def _send_notification(recipient_email, subject, message):
    webhook_url = os.getenv("GCHAT_WEBHOOK_URL")
    if webhook_url:
        try:
            payload = json.dumps({"text": f"*{subject}*\nTo: {recipient_email}\n{message}"}).encode("utf-8")
            req = urllib.request.Request(webhook_url, data=payload, headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=5)
            return
        except Exception as e:
            print(f"[Webhook Error] {e}")
    print(f"[Reminder Notification] To: {recipient_email} | {subject}: {message}")


@celery.task(name="tasks.send_daily_exam_reminders")
def send_daily_exam_reminders():
    tomorrow = date.today() + timedelta(days=1)
    slots = ExamSlot.query.filter_by(slot_date=tomorrow).all()

    sent_count = 0
    for s in slots:
        for b in s.bookings:
            if b.status == "booked" and b.student:
                msg = (
                    f"Reminder: Your exam '{s.examination.exam_name}' is scheduled on "
                    f"{s.slot_date} at {s.start_time.strftime('%H:%M')}."
                )
                _send_notification(b.student.email, "Upcoming Examination Reminder", msg)
                sent_count += 1

    return f"Sent {sent_count} reminders for {tomorrow}"


@celery.task(name="tasks.generate_monthly_report")
def generate_monthly_report():
    total_exams = Examination.query.count()
    conducted_exams = Examination.query.filter(
        Examination.status.in_(["closed", "completed"])
    ).count()
    total_participants = Booking.query.filter(Booking.status != "cancelled").count()
    total_examiners = (
        db.session.query(func.count(func.distinct(ExaminerDuty.examiner_id))).scalar() or 0
    )
    total_evaluated = Evaluation.query.count()

    report_path = os.path.join(EXPORT_DIR, f"monthly_report_{date.today().isoformat()}.html")
    html_content = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Monthly Examination Report</title></head>
<body style="font-family: Arial, sans-serif; padding: 24px;">
  <h2>Monthly Examination Report ({date.today().isoformat()})</h2>
  <table border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse; width: 420px;">
    <tr><th>Metric</th><th>Count</th></tr>
    <tr><td>Total Examinations Scheduled</td><td>{total_exams}</td></tr>
    <tr><td>Number of Exams Conducted</td><td>{conducted_exams}</td></tr>
    <tr><td>Number of Participants (Active Bookings)</td><td>{total_participants}</td></tr>
    <tr><td>Number of Examiners Involved</td><td>{total_examiners}</td></tr>
    <tr><td>Evaluated Submissions</td><td>{total_evaluated}</td></tr>
  </table>
</body>
</html>"""

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html_content)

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
