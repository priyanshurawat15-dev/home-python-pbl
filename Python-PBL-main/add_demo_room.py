# add_demo_room.py
from app import app
from models import db, Classroom

with app.app_context():
    c = Classroom(code='LH103', type='lecture', capacity=100, location='Demo Block')
    db.session.add(c)
    db.session.commit()
    print("Added classroom:", c.id, c.code, c.capacity, c.location)
