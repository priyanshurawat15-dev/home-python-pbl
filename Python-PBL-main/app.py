import csv
import os
from datetime import datetime
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SECRET_KEY'] = 'a_secure_default_key'
ALLOWED_EXTENSIONS = {'csv'}
TIMETABLE_FILEPATH = "pbl_tt.csv"

timetable_data = []

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def parse_time(time_str):
    time_str = time_str.strip()
    try:
        return datetime.strptime(time_str, '%H:%M').time()
    except ValueError:
        raise ValueError(f"Invalid time format: '{time_str}'. Expected HH:MM (24-hour).")

def load_timetable_data():
    global timetable_data
    timetable_data = []

    file_path = os.path.abspath(TIMETABLE_FILEPATH)
    if not os.path.exists(file_path):
        print(f"Timetable file not found at: {file_path}")
        return

    try:
        with open(file_path, mode='r', newline='') as file:
            fieldnames = [
                'teacher_email', 'teacher_name', 'classroom_code', 'room_type',
                'capacity', 'week_day', 'start_time', 'end_time', 'recurring'
            ]
            reader = csv.DictReader(file, fieldnames=fieldnames)
            try:
                next(reader)
            except StopIteration:
                print("CSV file is empty.")
                return

            for i, row in enumerate(reader, start=2):
                try:
                    row['capacity'] = int(row['capacity'])
                    row['week_day'] = int(row['week_day'])
                    row['start_time_obj'] = parse_time(row['start_time'])
                    row['end_time_obj'] = parse_time(row['end_time'])
                    row['recurring'] = row['recurring'].strip().lower() in ('true', '1')
                    timetable_data.append(row)
                except Exception as e:
                    print(f"Error on line {i}: {e}")

        print(f"Loaded {len(timetable_data)} timetable entries.")
    except Exception as e:
        print(f"Failed to load timetable: {e}")

load_timetable_data()

def check_availability(day, start_time, end_time):
    busy_rooms = set()
    for entry in timetable_data:
        if entry['week_day'] != day:
            continue
        entry_start, entry_end = entry['start_time_obj'], entry['end_time_obj']
        if entry_start < end_time and entry_end > start_time:
            busy_rooms.add(entry['classroom_code'])
    return busy_rooms

@app.route('/login', methods=['GET', 'POST'])
def login():
    role = request.args.get('role', 'Account')
    return render_template('login.html', role=role)

@app.route('/')
def index():
    return render_template('index2.html')

@app.route('/room_search')
def room_search_page():
    return render_template('room_search.html')

@app.route('/admin_dashboard')
def admin_dashboard_page():
    return render_template('index2.html')

@app.route('/teacher_schedule')
def teacher_schedule_page():
    return "<h1>Teacher Schedule View: Under Construction</h1>"

@app.route('/data_management')
def data_management_page():
    return render_template('data_management.html')

@app.route('/api/upload_timetable', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('No file part', 'danger')
        return redirect(url_for('data_management_page'))

    file = request.files['file']
    if file.filename == '':
        flash('No file selected', 'danger')
        return redirect(url_for('data_management_page'))

    if file and allowed_file(file.filename):
        filename = secure_filename(TIMETABLE_FILEPATH)
        try:
            file.save(os.path.join(os.getcwd(), filename))
            load_timetable_data()
            flash(f'Timetable "{filename}" uploaded successfully. Total entries: {len(timetable_data)}', 'success')
        except Exception as e:
            print(f"File upload error: {e}")
            flash('Error processing file upload.', 'danger')
    else:
        flash('Invalid file type. Please upload a CSV.', 'danger')

    return redirect(url_for('data_management_page'))

@app.route('/api/find_slot', methods=['POST'])
def find_slot():
    try:
        data = request.get_json()
        day = data.get('day')
        start_str = data.get('start_time')
        end_str = data.get('end_time')
        min_capacity = data.get('min_capacity')
        room_type = data.get('room_type')

        if not all([day, start_str, end_str, min_capacity]):
            return jsonify({'error': 'Missing required fields.'}), 400

        try:
            start_time = parse_time(start_str)
            end_time = parse_time(end_str)
            if start_time >= end_time:
                return jsonify({'error': 'Start time must be before end time.'}), 400
            min_capacity = int(min_capacity)
        except (ValueError, TypeError) as e:
            return jsonify({'error': str(e)}), 400

        if not timetable_data:
            return jsonify({'error': 'Timetable not loaded.'}), 500

        all_rooms = {}
        for entry in timetable_data:
            code = entry['classroom_code']
            if code not in all_rooms:
                all_rooms[code] = {
                    'classroom_code': code,
                    'room_type': entry['room_type'],
                    'capacity': entry['capacity']
                }

        try:
            day = int(day)
        except ValueError:
            return jsonify({'error': 'Day must be an integer (1-5).'}), 400

        busy_rooms = check_availability(day, start_time, end_time)
        available_rooms = [
            room for code, room in all_rooms.items()
            if code not in busy_rooms and room['capacity'] >= min_capacity and
               (room_type in (None, 'any') or room['room_type'] == room_type)
        ]

        return jsonify({'available_rooms': available_rooms}), 200

    except Exception as e:
        print(f"Server error in find_slot: {e}")
        return jsonify({'error': 'Internal server error.'}), 500

@app.route('/api/teachers_and_rooms')
def get_teachers_and_rooms():
    if not timetable_data:
        return jsonify({'error': 'Timetable not loaded.'}), 500

    teachers = {entry['teacher_name'] for entry in timetable_data}
    rooms = {entry['classroom_code'] for entry in timetable_data}
    room_types = {entry['room_type'] for entry in timetable_data}

    return jsonify({
        'timetable_entries': len(timetable_data),
        'teacher_count': len(teachers),
        'room_count': len(rooms),
        'teacher_names': sorted(teachers),
        'room_types': sorted(room_types)
    }), 200

if __name__ == '__main__':
    app.run(debug=True)
