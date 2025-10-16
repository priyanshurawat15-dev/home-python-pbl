# demo deails 
from app import app
from models import db, User

def create_user(email, password, role, name=None):
    u = User.query.filter_by(email=email).first()
    if u:
        print("Exists:", email)
        return u
    u = User(email=email, role=role, name=name or email)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()
    print("Created:", email)
    return u

with app.app_context():
    # id passwordd
    create_user("admin@college.edu", "Admin123", "admin", "College Admin")
    create_user("teacher1@college.edu", "Teacher123", "teacher", "Teacher One")
    create_user("student1@college.edu", "Student123", "student", "Student One")
    print("done.")
