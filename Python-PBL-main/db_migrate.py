import sqlite3
import os
from datetime import datetime

DB = os.path.join(os.path.dirname(__file__), "slotfinder.db")

def has_column(conn, table, column):
    cur = conn.execute(f"PRAGMA table_info({table})")
    cols = [r[1] for r in cur.fetchall()]
    return column in cols

def add_column_if_missing(conn, table, column, col_def, set_default=None):
    if has_column(conn, table, column):
        print(f"{table}.{column} already exists — skipping.")
        return False
    print(f"Adding column {table}.{column} ...")
    conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_def}")
    if set_default:
        conn.execute(f"UPDATE {table} SET {column} = ? WHERE {column} IS NULL", (set_default,))
    conn.commit()
    print("Done.")
    return True

def main():
    if not os.path.exists(DB):
        print("DB not found:", DB)
        return
    conn = sqlite3.connect(DB)
    try:
        # Add users.created_at column if missing
        add_column_if_missing(conn, "users", "created_at", "TEXT", set_default=datetime.utcnow().isoformat())
    finally:
        conn.close()
        print("Migration finished.")

if __name__ == "__main__":
    main()
