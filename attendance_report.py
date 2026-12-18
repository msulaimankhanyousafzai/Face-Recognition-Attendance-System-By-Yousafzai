import os
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from database import create_database


ROOT_DIR = Path(__file__).resolve().parent
DB_NAME = ROOT_DIR / "attendance.db"


def view_attendance():
    create_database()
    query = """
    SELECT
        students.name,
        attendance.roll_number,
        students.department,
        students.semester,
        students.class_name AS "Class",
        attendance.date,
        attendance.time,
        attendance.status
    FROM attendance
    LEFT JOIN students
    ON attendance.roll_number = students.roll_number
    ORDER BY attendance.date DESC, attendance.time DESC
    """

    with closing(sqlite3.connect(DB_NAME)) as conn:
        df = pd.read_sql_query(query, conn)

    if df.empty:
        print("No attendance records found.")
        return

    print("\n===== ATTENDANCE REPORT =====")
    print(df.to_string(index=False))

    attendance_dir = ROOT_DIR / "attendance"
    os.makedirs(attendance_dir, exist_ok=True)

    report_path = attendance_dir / "attendance_report.csv"
    df.to_csv(report_path, index=False)

    print("\nReport exported successfully!")
    print("Saved at:", report_path)


if __name__ == "__main__":
    view_attendance()
