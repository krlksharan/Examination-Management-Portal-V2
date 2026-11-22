from flask import Flask, jsonify, request
from models import User, db
app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'

with app.app_context():
    db.create_all()
    
    if not User.query.filter_by(role='admin').first():
        admin_user = User(username = 'admin', email="admin@edu.com", password='admin123')
        db.session.add(admin_user)
        db.session.commit()
   
        

@app.route('/admin/login', methods=['POST'])
def login():
    
    pass

@app.route('/api/data', methods=['GET'])
def get_data():
    data = {
        'message' : 'Hello, World!',
        'status' : 'success'
    }
    
    # return jsonify(data)
    return data

if __name__ == '__main__':
    app.run(debug = True)