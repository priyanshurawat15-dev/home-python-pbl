# utils.py - Helper functions for schedule logic and data parsing.
from datetime import datetime, time

def overlaps(start1_str: str, end1_str: str, start2_str: str, end2_str: str) -> bool:
    """
    Checks if two time ranges (HH:MM strings) overlap.
    A time range is defined by [start, end).
    """
    # Helper to convert HH:MM string to datetime.time object
    def parse_time(time_str: str) -> time:
        # We use a placeholder date just to work with time objects
        # We use strptime and then extract only the time component
        try:
            return datetime.strptime(time_str, '%H:%M').time()
        except ValueError:
            # Handle cases where the time might be in 12-hour format or missing leading zero
            # This is a safe fallback, but standard HH:MM (24-hour) is best.
            return datetime.strptime(time_str, '%I:%M %p').time()
            
    try:
        start1 = parse_time(start1_str)
        end1 = parse_time(end1_str)
        start2 = parse_time(start2_str)
        end2 = parse_time(end2_str)
    except Exception as e:
        print(f"Error parsing time strings for overlap check: {e}")
        return False

    # Check for overlap: Overlap occurs if one range starts before the other ends, AND
    # one range ends after the other starts.
    # Note: We treat End Times as exclusive, so end1 <= start2 or end2 <= start1 means no overlap.
    return (start1 < end2) and (start2 < end1)


def parse_csv_rows(reader) -> list:
    """
    Converts a CSV DictReader into a standardized list of row dictionaries.
    This step ensures all dictionary keys are lowercased and standardized, 
    making the data robust against various CSV header formats.
    """
    standardized_rows = []
    
    # Define expected columns and their potential variations
    column_mapping = {
        'teacher_email': ['teacher_email', 'email', 't_email'],
        'teacher_name': ['teacher_name', 'name', 't_name'],
        'classroom_code': ['classroom_code', 'room_code', 'code'],
        'room_type': ['room_type', 'type'],
        'capacity': ['capacity', 'cap'],
        'week_day': ['week_day', 'day', 'day_of_week'],
        'start_time': ['start_time', 'start'],
        'end_time': ['end_time', 'end'],
        'recurring': ['recurring', 'repeat']
    }

    # Normalize the incoming CSV headers (keys) to lowercase for reliable lookup
    # The reader is likely an instance of csv.DictReader
    
    # 1. Get the actual column names from the CSV file
    csv_headers = [h.strip().lower() for h in reader.fieldnames]

    # 2. Process each row
    for original_row in reader:
        new_row = {}
        for std_key, possible_keys in column_mapping.items():
            found_value = None
            
            # Find the value using any of the possible header keys
            for p_key in possible_keys:
                if p_key in csv_headers and original_row.get(p_key) is not None:
                    found_value = original_row.get(p_key)
                    break
            
            # Store the value under the standardized key
            new_row[std_key] = found_value
        
        # Ensure 'week_day' is handled, even if empty (default to 0/Sunday)
        if not new_row.get('week_day'):
            new_row['week_day'] = 0

        # Basic type conversion for capacity
        try:
            new_row['capacity'] = int(new_row['capacity']) if new_row['capacity'] else 0
        except ValueError:
            new_row['capacity'] = 0

        # Basic boolean conversion for recurring
        recurring_val = new_row.get('recurring', 'False').strip().lower()
        new_row['recurring'] = recurring_val in ('true', '1', 'yes')

        standardized_rows.append(new_row)
        
    return standardized_rows
