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
    phone_no = db.Column(db.String(20))
    department = db.Column(db.String(120))
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    
    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)
        
    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)
    
    def to_dict(self):
        return {
            "user_id": self.user_id,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "phone_no": self.phone_no,
            "department": self.department,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None # agr created_at none ho toh crash hone se bachane ke liye
        }
class Course(db.Model):
    __tablename__ = "courses"
    
    course_id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), nullable=False, default="active") # active | inactive
    created_at = db.Column(db.DateTime, default=utc_now)
    
    examinations = db.relationship("Examination", backref="course", lazy=True)
    
    def to_dict(self):
        return {
            "course_id": self.course_id,
            "course_code": self.course_code,
            "course_name": self.course_name,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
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
    instructions = db.Column(db.Text)
    results_published = db.Column(db.Boolean, nullable=False, default=False)
    
    
    assigned_examiners = db.relationship("ExaminerDuty", backref="examination", lazy=True, cascade="all, delete-orphan") #Is exam mein kon-kon sa examiners assigned hai uska list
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
    
class ExaminerProfile(db.Model):                                      
    __tablename__ = "examiner_profiles"                                  

    examiner_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), unique=True, nullable=False) 
    designation = db.Column(db.String(100))
    status = db.Column(db.String(20), nullable=False, default="approved")  # approved | inactive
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
    booking_date = db.Column(db.DateTime, default=utc_now)
    status = db.Column(db.String(20), nullable=False, default="booked")  # Status: booked | cancelled | completed

    # Ek student ek exam ke liye ek hi booking rakh sakta hai.
    __table_args__ = (
        db.UniqueConstraint("student_id", "exam_id", name="uq_student_exam"),
    )

    student = db.relationship("User", backref="bookings")   # booking.student aur user.bookings
    slot = db.relationship("ExamSlot", backref="bookings")  # booking.slot aur slot.bookings
    
class Evaluation(db.Model):
    __tablename__ = "evaluations"
    
    evaluation_id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.booking_id"), unique=True, nullable=False)  # 1 booking = 1 evaluation
    student_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)  # Har jagah users.user_id rakhna consistent hai
    exam_id = db.Column(db.Integer, db.ForeignKey("examinations.exam_id"), nullable=False)
    total_marks = db.Column(db.Float, nullable=False, default=0.0)
    remarks = db.Column(db.Text)
    evaluation_date = db.Column(db.DateTime, default=utc_now)
    status = db.Column(db.String(20), nullable=False, default="evaluated")  # evaluated | published
    
    booking = db.relationship("Booking", backref=db.backref("evaluation", uselist=False))
    student = db.relationship("User", foreign_keys=[student_id], backref="evaluations_received")  # foreign_keys batana zaroori hai
    examiner = db.relationship("User", foreign_keys=[examiner_id], backref="evaluations_given")
    rubric_scores = db.relationship("RubricScore", backref="evaluation", lazy=True, cascade="all, delete-orphan")
    
class ExaminerDuty(db.Model):
    __tablename__ = "examiner_duties"
    
    duty_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("examinations.exam_id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    assigned_at = db.Column(db.DateTime, default=utc_now)
    
    __table_args__ = (
        db.UniqueConstraint("exam_id", "examiner_id", name="uq_exam_examiner_duty"),
    )
    examiner = db.relationship("User", backref="duties")
    
class RubricScore(db.Model):
    __tablename__ ="rubric_scores"                                      

    score_id = db.Column(db.Integer, primary_key=True)                   
    evaluation_id = db.Column(db.Integer, db.ForeignKey("evaluations.evaluation_id"), nullable=False)
    rubric_id = db.Column(db.Integer, db.ForeignKey("rubrics.rubric_id"), nullable=False)
    marks_awarded = db.Column(db.Float, nullable=False, default=0.0)     
    remarks = db.Column(db.String(255))

    rubric = db.relationship("Rubric")
    
    __table_args__ = (
        db.UniqueConstraint("evaluation_id", "rubric_id", name="uq_evaluation_rubric"),
        )                   
    