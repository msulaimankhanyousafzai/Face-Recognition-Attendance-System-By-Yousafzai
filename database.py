from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().with_name("attendance.db")

def create_database():
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll_number TEXT UNIQUE NOT NULL,
                department TEXT NOT NULL DEFAULT '',
                semester TEXT NOT NULL DEFAULT '',
                class_name TEXT NOT NULL DEFAULT ''
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_number TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        student_columns = {
            row[1] for row in connection.execute("PRAGMA table_info(students)")
        }
        for column in ("department", "semester", "class_name"):
            if column not in student_columns:
                connection.execute(
                    f"ALTER TABLE students ADD COLUMN {column} "
                    "TEXT NOT NULL DEFAULT ''"
                )

    print("Database created successfully!")


def add_student(name, roll_number, department="", semester="", class_name=""):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        try:
            connection.execute(
                """
                INSERT INTO students (name, roll_number, department, semester, class_name)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, roll_number, department, semester, class_name),
            )
        except sqlite3.IntegrityError:
            return False
    return True


def get_students():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        return connection.execute(
            """
            SELECT id, name, roll_number, department, semester, class_name
            FROM students
            ORDER BY name
            """
        ).fetchall()


def delete_student(roll_number):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute(
            "DELETE FROM attendance WHERE roll_number = ?",
            (roll_number,),
        )
        cursor = connection.execute(
            "DELETE FROM students WHERE roll_number = ?",
            (roll_number,),
        )
        return cursor.rowcount > 0


def delete_attendance_record(record_id):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.execute(
            "DELETE FROM attendance WHERE id = ?",
            (record_id,),
        )
        return cursor.rowcount > 0


def record_attendance(roll_number, status="Present"):
    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        student_exists = connection.execute(
            "SELECT 1 FROM students WHERE roll_number = ?",
            (roll_number,),
        ).fetchone()
        if student_exists is None:
            return False

        already_marked = connection.execute(
            "SELECT 1 FROM attendance WHERE roll_number = ? AND date = ?",
            (roll_number, date),
        ).fetchone()
        if already_marked:
            return False

        connection.execute(
            "INSERT INTO attendance (roll_number, date, time, status) "
            "VALUES (?, ?, ?, ?)",
            (roll_number, date, time, status),
        )
    return True


def get_attendance(date=None):
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    with closing(sqlite3.connect(DB_PATH)) as connection:
        return connection.execute(
            """
            SELECT attendance.roll_number, students.name,
                   attendance.date, attendance.time, attendance.status
            FROM attendance
            LEFT JOIN students
                ON students.roll_number = attendance.roll_number
            WHERE attendance.date = ?
            ORDER BY attendance.time DESC
            """,
            (date,),
        ).fetchall()


def search_attendance(date=None, student=None, semester=None):
    query = """
        SELECT attendance.id, students.name, attendance.roll_number,
               students.department, students.semester, students.class_name,
               attendance.date, attendance.time, attendance.status
        FROM attendance
        LEFT JOIN students
            ON students.roll_number = attendance.roll_number
    """
    conditions = []
    parameters = []

    if date:
        conditions.append("attendance.date = ?")
        parameters.append(date)
    if student:
        conditions.append(
            "(students.name LIKE ? OR attendance.roll_number LIKE ?)"
        )
        search_term = f"%{student.strip()}%"
        parameters.extend((search_term, search_term))
    if semester:
        conditions.append("students.semester LIKE ?")
        parameters.append(f"%{semester.strip()}%")

    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY attendance.date DESC, attendance.time DESC"

    with closing(sqlite3.connect(DB_PATH)) as connection:
        return connection.execute(query, parameters).fetchall()


if __name__ == "__main__":
    create_database()
