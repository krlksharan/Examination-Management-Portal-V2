from flask import Flask, jsonify
from config import Config
from extensions import db, jwt
from seed import create_admin
from models import User, Course, Examination, ExaminerProfile, ExamSlot, Rubric, Booking, Evaluation, ExaminerDuty, RubricScore
from routes.register import register_bp
from routes.login import login_bp
from routes.admin_courses import admin_course_bp
from routes.admin_exams import admin_exam_bp
from routes.examiner_routes import examiner_bp
from routes.student_routes import student_bp



    
def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    jwt.init_app(app)
    
    app.register_blueprint(register_bp, url_prefix="/api/auth")
    app.register_blueprint(login_bp, url_prefix="/api/auth")
    app.register_blueprint(admin_course_bp, url_prefix="/api/admin")
    app.register_blueprint(admin_exam_bp, url_prefix="/api/admin")
    app.register_blueprint(examiner_bp, url_prefix="/api/examiner")
    app.register_blueprint(student_bp, url_prefix="/api/student")


    @app.route('/api/health')
    def health():
        return jsonify({"status": "ok"})
    
    with app.app_context():
        db.create_all()
        create_admin()
        
    return app

if __name__ == "__main__":
    create_app().run(debug=True)
    
