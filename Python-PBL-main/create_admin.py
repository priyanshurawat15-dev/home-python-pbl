import os
from getpass import getpass
from flask import Flask
from models import db, User

BASE = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE, 'slotfinder.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def create_admin_user():
    print("Create Admin Account")

    name = input("Admin name: ").strip()
    email = input("Admin email: ").strip().lower()
    if not email:
        print("Email cannot be empty.")
        return

    while True:
        password = getpass("Password (min 6 chars): ")
        if len(password) >= 6:
            break
        print("Too short. Try again.")

    with app.app_context():
        user = User.query.filter_by(email=email).first()

        if user:
            print(f"User '{email}' exists. Updating to admin.")
            user.role = 'admin'
            user.name = name or user.name
            user.set_password(password)
            db.session.commit()
            print("Updated successfully.")
            return

        admin = User(email=email, name=name, role="admin")
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()

        print("Admin created successfully. You can now log in.")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    create_admin_user()
