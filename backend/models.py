from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

class User(db.Model):
    __tablename__ = "users"
    
    user_id = db.Column(db.Integer, primary_key = True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(120), unique=True, nullable =True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=True)
    role = db.Column(db.String(20), nullable=False, default='student') # 'student', 'admin', 'examiner'