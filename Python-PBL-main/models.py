# models.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

# database object
db = SQLAlchemy()
# -----------------
# User (auth) model
# -----------------
class User(db.Model, UserMixin):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)   # 'admin' | 'teacher' | 'student'
    name = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"

# -----------------
# Classroom model
# -----------------
class Classroom(db.Model):
    __tablename__ = "classrooms"
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(100), unique=True, nullable=False)   # e.g. LH101
    type = db.Column(db.String(50), default="lecture")   # lecture / lab / seminar
    capacity = db.Column(db.Integer, default=0)
    location = db.Column(db.String(200), nullable=True)

    def __repr__(self):
        return f"<Classroom {self.code} ({self.type})>"

# -----------------
# Teacher model
# -----------------
class Teacher(db.Model):
    __tablename__ = "teachers"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    dept = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Teacher {self.name} {self.email}>"

# -----------------
# Timetable model
# -----------------
class Timetable(db.Model):
    __tablename__ = "timetable"
    id = db.Column(db.Integer, primary_key=True)
    # note: foreign key references the explicit tablenames above
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=False)
    classroom_id = db.Column(db.Integer, db.ForeignKey('classrooms.id'), nullable=False)
    week_day = db.Column(db.Integer, default=0)   # 0..6 (choose convention)
    start_time = db.Column(db.String(8), nullable=False)  # "HH:MM"
    end_time = db.Column(db.String(8), nullable=False)    # "HH:MM"
    recurring = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Timetable t{self.teacher_id} c{self.classroom_id} wd{self.week_day} {self.start_time}-{self.end_time}>"

# -----------------
# Conflict model
# -----------------
class Conflict(db.Model):
    __tablename__ = "conflicts"
    id = db.Column(db.Integer, primary_key=True)
    conflict_type = db.Column(db.String(40))            # e.g. 'room_double' | 'teacher_overlap'
    timetable_ids = db.Column(db.String(300))           # e.g. "12,18" - simple CSV of ids (or JSON later)
    description = db.Column(db.String(400))
    resolved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Conflict {self.conflict_type} resolved={self.resolved}>"
