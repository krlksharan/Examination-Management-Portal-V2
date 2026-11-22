from datetime import datetime, timezone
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