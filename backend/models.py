from datetime import datetime, timezone, date
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

def utc_now():
    return datetime.now(timezone.utc)

class User(db.Model):
    __tablename__ = "users"
    
    user_id = db.Column(db.Integer, primary_key = True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student') # 'student', 'admin', 'examiner'
    created_at = db.Column(db.DateTime, default=utc_now)
    
    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)
        
    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)
    
    
class Course(db.Model):
    __tablename__ = "courses"
    
    course_id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), nullable=False, default="active") # active | inactive
    created_at = db.Column(db.DateTime, default=utc_now)
    
    examinations = db.relationship("Examination", backref="course", lazy=True)
    
class Examination(db.Model):
    __tablename__ = "examinations"
    
    exam_id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.course_id"), nullable=False)
    exam_name = db.Column(db.String(120), nullable=False)
    exam_type = db.Column(db.String(30), nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    
    slot_creation_start = db.Column(db.DateTime)
    slot_creation_end = db.Column(db.DateTime)
    booking_start = db.Column(db.DateTime)
    booking_end = db.Column(db.DateTime)
    # draft | slot_creation | booking_open | closed | completed 
    status = db.Column(db.String(30), nullable=False, default="draft")
    created_at = db.Column(db.DateTime, default=utc_now)
    
    rubrics = db.relationship("Rubric", backref="examination", lazy=True)
    
class Rubric(db.Model):
    __tablename__ = "rubrics"
    
    rubric_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("examinations.exam_id"), nullable=False)
    criterion_name = db.Column(db.String(120), nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Float, default=1.0)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=utc_now)
    
# ===================================================================
    
class ExaminerProfile(db.Model):
    __tablename__ = "examiner_profiles"
    
    examiner_id = db.Column(db.Integer, primary_key=True, unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), unique=True, nullable=False)
    contact_details = db.Column(db.String(120))
    department = db.Column(db.String(120))
    status = db.Column(db.String(20), nullable=False, default="pending") # pending | approved | inactive
    created_at = db.Column(db.DateTime, default=utc_now)
    
    
    user = db.relationship("User", backref=db.backref("examiner_profile", uselist=False))
       
    
class ExamSlot(db.Model):
    __tablename__ = "exam_slots"
    
    slot_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("examinations.exam_id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    slot_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    max_capacity = db.Column(db.Integer, nullable=False, default =1)
    available_seats = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="open") # open | full | cancelled
    meeting_link = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=utc_now)
    
    examination = db.relationship("Examination", backref="slots")
    examiner = db.relationship("User", backref="slots_created")
    
class Booking(db.Model):
    __tablename__ = "bookings"  # Table ka naam

    booking_id = db.Column(db.Integer, primary_key=True)  
    student_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False) 
    slot_id = db.Column(db.Integer, db.ForeignKey("exam_slots.slot_id"), nullable=False)  
    exam_id = db.Column(db.Integer, db.ForeignKey("examinations.exam_id"), nullable=False) 
    booking_date = db.Column(db.DateTime, default=utc_now)  # Booking Date: kab book kiya (date + time)
    status = db.Column(db.String(20), nullable=False, default="booked")  # Status: booked | cancelled | completed

    # Ek student ek exam ke liye ek hi booking rakh sakta hai.
    # Comma zaroori hai, taaki ye tuple bane
    __table_args__ = (
        db.UniqueConstraint("student_id", "exam_id", name="uq_student_exam"),
    )

    student = db.relationship("User", backref="bookings")   # booking.student aur user.bookings
    slot = db.relationship("ExamSlot", backref="bookings")  # booking.slot aur slot.bookings