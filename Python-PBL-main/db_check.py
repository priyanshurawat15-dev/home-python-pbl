# database check file
import os
import sys

print("Running db_check.py ...")

# project db filename (same folder)
DB_FILE = "slotfinder.db"
print("Project folder:", os.getcwd())
print("Looking for DB file:", DB_FILE)

if not os.path.exists(DB_FILE):
    print("=> DB file not found:", DB_FILE)
    print("List of files in folder:")
    for f in sorted(os.listdir(".")):
        print(" ", f)
    sys.exit(0)

size = os.path.getsize(DB_FILE)
print(f"=> DB file found: {DB_FILE} (size: {size} bytes)")

# import app  or module 
try:
    from app import app
    from models import db, Teacher, Classroom, Timetable
except Exception as e:
    print("ERROR importing app/models:", repr(e))
    sys.exit(1)

try:
    with app.app_context():
        tcount = Teacher.query.count()
        ccount = Classroom.query.count()
        ttcount = Timetable.query.count()
        print("=== Counts ===")
        print(" teachers:", tcount)
        print(" classrooms:", ccount)
        print(" timetable entries:", ttcount)

        if tcount:
            print("\nSample teachers (up to 5):")
            for t in Teacher.query.limit(5).all():
                print(" ", t.id, getattr(t, "email", None), getattr(t, "name", None))
        else:
            print("\nNo teachers found")

        if ccount:
            print("\nSample classrooms (up to 5):")
            for c in Classroom.query.limit(5).all():
                print(" ", c.id, getattr(c, "code", None), getattr(c, "type", None),
                      getattr(c, "capacity", None), getattr(c, "location", None))
        else:
            print("\nNo classrooms found")

        if ttcount:
            print("\nSample timetable rows (up to 10):")
            for tt in Timetable.query.limit(10).all():
                print(" ", tt.id, tt.teacher_id, tt.classroom_id, tt.week_day, tt.start_time, tt.end_time)
        else:
            print("\nNo timetable rows found")

except Exception as e:
    import traceback
    print("ERROR while querying DB:")
    traceback.print_exc()
    sys.exit(2)

print("\ndb_check.py finished.")
