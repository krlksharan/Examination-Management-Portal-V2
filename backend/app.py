from flask import Flask, jsonify
from config import Config
from extensions import db, jwt
from seed import create_admin
from models import User, Course, Examination, ExaminerProfile, ExamSlot, Rubric, Booking, Evaluation, ExaminerDuty, RubricScore


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    jwt.init_app(app)
    
    
    @app.route('/api/health')
    def health():
        return jsonify({"status": "ok"})
    
    with app.app_context():
        db.create_all()
        create_admin()
        
    return app

if __name__ == "__main__":
    create_app().run(debug=True)