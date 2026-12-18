import shutil
import subprocess
import sys
import tkinter as tk
from datetime import date, datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import pandas as pd

from database import (
    add_student,
    create_database,
    delete_attendance_record,
    delete_student as delete_student_record,
    get_students,
    search_attendance,
)


ROOT_DIR = Path(__file__).resolve().parent
DATASET_DIR = ROOT_DIR / "dataset"
MODEL_DIR = ROOT_DIR / "models"
REPORT_COLUMNS = (
    "Student Name",
    "Roll Number",
    "Department",
    "Semester",
    "Class",
    "Date",
    "Time",
    "Status",
)

create_database()

root = tk.Tk()
root.title("Face Recognition Smart Attendance System")
root.geometry("1280x900")
root.minsize(1000, 700)

active_process = None
status_text = tk.StringVar(value="Register a student to get started.")
report_records = []

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=12, pady=12)

students_tab = ttk.Frame(notebook, padding=12)
dashboard_tab = ttk.Frame(notebook, padding=12)
reports_tab = ttk.Frame(notebook, padding=12)
notebook.add(students_tab, text="Students")
notebook.add(dashboard_tab, text="Attendance Dashboard")
notebook.add(reports_tab, text="Reports")


def create_table(parent, column_specs, height):
    table_frame = ttk.Frame(parent)
    table_frame.pack(fill="both", expand=True)

    table = ttk.Treeview(
        table_frame,
        columns=tuple(spec[0] for spec in column_specs),
        show="headings",
        height=height,
        selectmode="browse",
    )
    for column, heading, width in column_specs:
        table.heading(column, text=heading)
        table.column(column, width=width, minwidth=60, anchor="w")

    vertical_scrollbar = ttk.Scrollbar(
        table_frame, orient="vertical", command=table.yview
    )
    horizontal_scrollbar = ttk.Scrollbar(
        table_frame, orient="horizontal", command=table.xview
    )
    table.configure(
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set,
    )
    table.grid(row=0, column=0, sticky="nsew")
    vertical_scrollbar.grid(row=0, column=1, sticky="ns")
    horizontal_scrollbar.grid(row=1, column=0, sticky="ew")
    table_frame.rowconfigure(0, weight=1)
    table_frame.columnconfigure(0, weight=1)
    return table


student_form = ttk.LabelFrame(
    students_tab, text="Register student", padding=10
)
student_form.pack(fill="x")

student_entries = {}
student_fields = (
    ("Student name", "name"),
    ("Roll number", "roll_number"),
    ("Department", "department"),
    ("Semester", "semester"),
    ("Class", "class_name"),
)
for index, (label, field) in enumerate(student_fields):
    row = index // 3
    column = (index % 3) * 2
    ttk.Label(student_form, text=label).grid(
        row=row, column=column, sticky="w", padx=5, pady=5
    )
    entry = ttk.Entry(student_form, width=24)
    entry.grid(row=row, column=column + 1, sticky="ew", padx=5, pady=5)
    student_entries[field] = entry

student_form.columnconfigure(1, weight=1)
student_form.columnconfigure(3, weight=1)
student_form.columnconfigure(5, weight=1)

student_list_frame = ttk.LabelFrame(
    students_tab, text="Registered students", padding=8
)
student_list_frame.pack(fill="both", expand=True, pady=(12, 0))
student_table = create_table(
    student_list_frame,
    (
        ("id", "ID", 55),
        ("name", "Student name", 180),
        ("roll", "Roll number", 130),
        ("department", "Department", 160),
        ("semester", "Semester", 110),
        ("class", "Class", 120),
    ),
    height=12,
)

student_actions = ttk.Frame(students_tab)
student_actions.pack(fill="x", pady=10)

dashboard_header = ttk.Frame(dashboard_tab)
dashboard_header.pack(fill="x", pady=(0, 8))
ttk.Label(dashboard_header, text="Date (YYYY-MM-DD):").pack(
    side="left", padx=(0, 6)
)
dashboard_date = ttk.Entry(dashboard_header, width=14)
dashboard_date.insert(0, date.today().isoformat())
dashboard_date.pack(side="left")
dashboard_summary = tk.StringVar()
ttk.Label(dashboard_header, textvariable=dashboard_summary).pack(
    side="right", padx=8
)

attendance_frame = ttk.LabelFrame(
    dashboard_tab, text="Attendance for selected date", padding=8
)
attendance_frame.pack(fill="both", expand=True)
attendance_table = create_table(
    attendance_frame,
    (
        ("name", "Student name", 170),
        ("roll", "Roll number", 120),
        ("department", "Department", 145),
        ("semester", "Semester", 100),
        ("class", "Class", 100),
        ("date", "Date", 105),
        ("time", "Time", 90),
        ("status", "Status", 90),
    ),
    height=18,
)

dashboard_actions = ttk.Frame(dashboard_tab)
dashboard_actions.pack(fill="x", pady=10)

report_filters = ttk.LabelFrame(reports_tab, text="Search attendance", padding=10)
report_filters.pack(fill="x", pady=(0, 10))
ttk.Label(report_filters, text="Date (YYYY-MM-DD)").grid(
    row=0, column=0, sticky="w", padx=5, pady=4
)
report_date = ttk.Entry(report_filters, width=16)
report_date.grid(row=1, column=0, padx=5, pady=4)
ttk.Label(report_filters, text="Student name or roll number").grid(
    row=0, column=1, sticky="w", padx=5, pady=4
)
report_student = ttk.Entry(report_filters, width=28)
report_student.grid(row=1, column=1, padx=5, pady=4)
ttk.Label(report_filters, text="Semester").grid(
    row=0, column=2, sticky="w", padx=5, pady=4
)
report_semester = ttk.Entry(report_filters, width=18)
report_semester.grid(row=1, column=2, padx=5, pady=4)

report_table_frame = ttk.LabelFrame(
    reports_tab, text="Matching attendance records", padding=8
)
report_table_frame.pack(fill="both", expand=True)
report_table = create_table(
    report_table_frame,
    (
        ("name", "Student name", 170),
        ("roll", "Roll number", 120),
        ("department", "Department", 145),
        ("semester", "Semester", 100),
        ("class", "Class", 100),
        ("date", "Date", 105),
        ("time", "Time", 90),
        ("status", "Status", 90),
    ),
    height=18,
)
report_actions = ttk.Frame(reports_tab)
report_actions.pack(fill="x", pady=10)


def task_is_running():
    return active_process is not None and active_process.poll() is None


def poll_script(process, script_name):
    global active_process

    return_code = process.poll()
    if return_code is None:
        root.after(250, lambda: poll_script(process, script_name))
        return

    if active_process is process:
        active_process = None

    if return_code != 0:
        status_text.set(f"{script_name} failed (exit code {return_code}).")
        messagebox.showerror(
            "Script failed",
            f"{script_name} exited with code {return_code}. Check the terminal "
            "for details.",
        )
        return

    status_text.set(f"{script_name} finished.")
    if script_name == "mark_attendance.py":
        dashboard_date.delete(0, tk.END)
        dashboard_date.insert(0, date.today().isoformat())
        refresh_dashboard()
        refresh_report()


def run_script(script_name, arguments=()):
    global active_process

    if task_is_running():
        messagebox.showwarning(
            "Another task is running",
            "Close the camera window with Q or wait for the current task to finish.",
        )
        return

    script_path = ROOT_DIR / script_name
    if not script_path.is_file():
        messagebox.showerror("Script not found", f"Could not find {script_path}.")
        return

    if script_name in ("recognize_faces.py", "mark_attendance.py"):
        model_path = MODEL_DIR / "face_model.yml"
        labels_path = MODEL_DIR / "labels.json"
        if not model_path.is_file() or not labels_path.is_file():
            messagebox.showwarning(
                "Model not found",
                "Capture student face samples and train the model first.",
            )
            return

    try:
        process = subprocess.Popen(
            [sys.executable, str(script_path), *arguments],
            cwd=str(ROOT_DIR),
        )
    except OSError as error:
        messagebox.showerror("Could not start task", str(error))
        return

    active_process = process
    status_text.set(f"{script_name} is running.")
    root.after(250, lambda: poll_script(process, script_name))


def refresh_students():
    for item in student_table.get_children():
        student_table.delete(item)
    for student in get_students():
        student_table.insert(
            "", "end", iid=str(student[0]), values=student
        )


def refresh_dashboard():
    selected_date = dashboard_date.get().strip()
    if selected_date:
        try:
            datetime.strptime(selected_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning(
                "Invalid date", "Use the date format YYYY-MM-DD."
            )
            return

    records = search_attendance(date=selected_date or None)
    for item in attendance_table.get_children():
        attendance_table.delete(item)
    for record in records:
        attendance_table.insert(
            "", "end", iid=str(record[0]), values=record[1:]
        )

    dashboard_summary.set(
        f"Registered students: {len(get_students())}  |  "
        f"Present on selected date: {len(records)}"
    )


def refresh_report():
    global report_records

    selected_date = report_date.get().strip()
    if selected_date:
        try:
            datetime.strptime(selected_date, "%Y-%m-%d")
        except ValueError:
            report_records = []
            for item in report_table.get_children():
                report_table.delete(item)
            messagebox.showwarning(
                "Invalid date", "Use the date format YYYY-MM-DD."
            )
            return

    report_records = search_attendance(
        date=selected_date or None,
        student=report_student.get().strip() or None,
        semester=report_semester.get().strip() or None,
    )
    for item in report_table.get_children():
        report_table.delete(item)
    for record in report_records:
        report_table.insert(
            "", "end", iid=str(record[0]), values=record[1:]
        )
    status_text.set(f"Found {len(report_records)} matching attendance records.")


def clear_report_filters():
    for entry in (report_date, report_student, report_semester):
        entry.delete(0, tk.END)
    refresh_report()


def export_report():
    refresh_report()
    if not report_records:
        messagebox.showinfo("Report", "No matching attendance records to export.")
        return

    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")],
        initialfile="attendance_report.csv",
    )
    if not path:
        return

    data = [record[1:] for record in report_records]
    pd.DataFrame(data, columns=REPORT_COLUMNS).to_csv(path, index=False)
    messagebox.showinfo("Success", "Filtered attendance report exported.")


def register_student():
    if task_is_running():
        messagebox.showwarning(
            "Task running", "Wait for the current face task to finish first."
        )
        return

    student = {
        field: entry.get().strip()
        for field, entry in student_entries.items()
    }
    if not all(student.values()):
        messagebox.showwarning(
            "Missing information",
            "Enter the student's name, roll number, department, semester, and class.",
        )
        return

    if not add_student(
        student["name"],
        student["roll_number"],
        student["department"],
        student["semester"],
        student["class_name"],
    ):
        messagebox.showerror(
            "Duplicate roll number", "That roll number is already registered."
        )
        return

    for entry in student_entries.values():
        entry.delete(0, tk.END)
    refresh_students()
    refresh_dashboard()
    refresh_report()
    status_text.set(f"Registered {student['name']}. Capture face samples next.")


def capture_selected_faces():
    selected = student_table.selection()
    if not selected:
        messagebox.showwarning(
            "No student selected", "Select a registered student first."
        )
        return

    values = student_table.item(selected[0], "values")
    _, name, roll_number, _, _, _ = values
    run_script(
        "capture_faces.py",
        ("--name", name, "--roll-number", roll_number),
    )


def remove_student():
    if task_is_running():
        messagebox.showwarning(
            "Task running", "Wait for the current face task to finish first."
        )
        return

    selected = student_table.selection()
    if not selected:
        messagebox.showwarning(
            "No student selected", "Select a student to delete."
        )
        return

    values = student_table.item(selected[0], "values")
    _, name, roll_number, _, _, _ = values
    confirmed = messagebox.askyesno(
        "Delete student",
        f"Delete {name} ({roll_number}), their attendance history and face "
        "samples? The trained model will also be removed and must be retrained.",
    )
    if not confirmed:
        return

    dataset_root = DATASET_DIR.resolve()
    face_samples = (dataset_root / roll_number).resolve()
    if face_samples.parent != dataset_root:
        messagebox.showerror(
            "Invalid face-data path",
            "The student's face-data folder is outside the dataset directory.",
        )
        return

    try:
        if face_samples.is_dir():
            shutil.rmtree(face_samples)
        for model_file in (
            MODEL_DIR / "face_model.yml",
            MODEL_DIR / "labels.json",
        ):
            if model_file.exists():
                model_file.unlink()
    except OSError as error:
        messagebox.showerror("Could not remove student files", str(error))
        return

    if not delete_student_record(roll_number):
        messagebox.showerror(
            "Student not found",
            "The student record could not be found in the database.",
        )
        return

    refresh_students()
    refresh_dashboard()
    refresh_report()
    status_text.set(
        "Student and associated data deleted. Retrain before recognition."
    )


def remove_attendance_record():
    if task_is_running():
        messagebox.showwarning(
            "Task running", "Wait for the current face task to finish first."
        )
        return

    selected = attendance_table.selection()
    if not selected:
        messagebox.showwarning(
            "No record selected", "Select an attendance record to delete."
        )
        return

    values = attendance_table.item(selected[0], "values")
    name, roll_number, _, _, _, record_date, record_time, _ = values
    confirmed = messagebox.askyesno(
        "Delete attendance record",
        f"Delete {name} ({roll_number}) attendance on "
        f"{record_date} at {record_time}?",
    )
    if not confirmed:
        return

    if not delete_attendance_record(int(selected[0])):
        messagebox.showerror(
            "Record not found",
            "The selected attendance record could not be found.",
        )
        return

    refresh_dashboard()
    refresh_report()
    status_text.set("Attendance record deleted.")


def close_app():
    if task_is_running():
        messagebox.showwarning(
            "Task still running",
            "Close the camera window with Q and wait for the task to finish "
            "before closing the app.",
        )
        return
    root.destroy()


ttk.Button(
    student_form,
    text="Register student",
    command=register_student,
).grid(row=1, column=4, sticky="ew", padx=5, pady=5)
ttk.Button(
    student_actions,
    text="Test face detection",
    command=lambda: run_script("face_detection.py"),
).pack(side="left", padx=5)
ttk.Button(
    student_actions,
    text="Capture selected student's face",
    command=capture_selected_faces,
).pack(side="left", padx=5)
ttk.Button(
    student_actions,
    text="Train model",
    command=lambda: run_script("train_model.py"),
).pack(side="left", padx=5)
ttk.Button(
    student_actions,
    text="Delete selected student",
    command=remove_student,
).pack(side="left", padx=5)

ttk.Button(
    dashboard_header,
    text="Refresh",
    command=refresh_dashboard,
).pack(side="left", padx=8)
ttk.Button(
    dashboard_actions,
    text="Recognize faces",
    command=lambda: run_script("recognize_faces.py"),
).pack(side="left", padx=5)
ttk.Button(
    dashboard_actions,
    text="Mark attendance",
    command=lambda: run_script("mark_attendance.py"),
).pack(side="left", padx=5)
ttk.Button(
    dashboard_actions,
    text="Delete selected attendance record",
    command=remove_attendance_record,
).pack(side="left", padx=5)

ttk.Button(
    report_filters,
    text="Search",
    command=refresh_report,
).grid(row=1, column=3, padx=5, pady=4)
ttk.Button(
    report_filters, text="Clear filters", command=clear_report_filters
).grid(row=1, column=4, padx=5, pady=4)
ttk.Button(
    report_actions,
    text="Export filtered CSV",
    command=export_report,
).pack(side="left", padx=5)

ttk.Label(root, textvariable=status_text, anchor="w").pack(
    fill="x", padx=16, pady=(0, 10)
)

refresh_students()
refresh_dashboard()
refresh_report()
root.protocol("WM_DELETE_WINDOW", close_app)
root.mainloop()
