# test userrr
"""
Run this in project root (where app.py is).
Makes three demo users: admin / teacher / student.
Dev-only helper — do NOT use in production.
"""
from app import app
from models import db, User
from werkzeug.security import generate_password_hash
import getpass

# demo id passwordd
DEMO_USERS = [
    ("admin@college.edu", "Admin User", "admin", "AdminPass123"),
    ("teacher1@college.edu", "Teacher One", "teacher", "TeachPass123"),
    ("student1@college.edu", "Student One", "student", "StudPass123"),
]

with app.app_context():
    print("Creating demo users (if not present)...")
    for email, name, role, pwd in DEMO_USERS:
        u = User.query.filter_by(email=email.lower().strip()).first()
        if u:
            print(f"- user exists: {email} (role={u.role}) — skipping")
            continue

        # create user
        try:
            u = User(email=email.lower().strip(), name=name, role=role)
        except TypeError:
           
        
            u = User()
            u.email = email.lower().strip()
            u.name = name
            u.role = role

        if hasattr(u, "set_password") and callable(getattr(u, "set_password")):
            u.set_password(pwd)
        else:
  

            if hasattr(u, "password_hash"):
                u.password_hash = generate_password_hash(pwd)
            else:
                
                setattr(u, "password", pwd)

        db.session.add(u)
        db.session.commit()
        print(f"- created: {email} / role={role} / pwd={pwd}")

    print("Done. Demo users created (or already existed).")
    print("Logins:")
    for email, name, role, pwd in DEMO_USERS:
        print(f"  {role}  -> email: {email}   password: {pwd}")
