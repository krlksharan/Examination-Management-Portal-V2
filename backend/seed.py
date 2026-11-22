from extensions import db
from models import User

def create_admin():
    if User.query.filter_by(role='admin').first():
        return

    admin = User(full_name="Administrator", email="admin@edu.com", role="admin")
    admin.set_password("admin123")
    db.session.add(admin)
    db.session.commit()
    print("Admin created: admin@edu.com")
    