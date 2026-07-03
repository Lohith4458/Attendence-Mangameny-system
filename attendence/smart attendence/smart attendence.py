import json
import os
from datetime import date

STUDENT_FILE = "students.json"
ATTENDANCE_FILE = "attendance.json"

# Load data
def load_data(file):
    if os.path.exists(file):
        with open(file, "r") as f:
            return json.load(f)
    return []

# Save data
def save_data(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)

# Add Student
def add_student():
    students = load_data(STUDENT_FILE)

    student = {
        "id": input("Enter Student ID: "),
        "name": input("Enter Student Name: "),
        "department": input("Enter Department: ")
    }

    students.append(student)
    save_data(STUDENT_FILE, students)

    print("Student Added Successfully!")

# Mark Attendance
def mark_attendance():
    attendance = load_data(ATTENDANCE_FILE)

    student_id = input("Enter Student ID: ")

    record = {
        "student_id": student_id,
        "date": str(date.today()),
        "status": "Present"
    }

    attendance.append(record)
    save_data(ATTENDANCE_FILE, attendance)

    print("Attendance Marked Successfully!")

# View Students
def view_students():
    students = load_data(STUDENT_FILE)

    print("\n--- Students List ---")
    for s in students:
        print(f"ID: {s['id']} | Name: {s['name']} | Dept: {s['department']}")

# View Attendance
def view_attendance():
    attendance = load_data(ATTENDANCE_FILE)

    print("\n--- Attendance Records ---")
    for a in attendance:
        print(f"Student ID: {a['student_id']} | Date: {a['date']} | Status: {a['status']}")

# Attendance Percentage
def attendance_percentage():
    student_id = input("Enter Student ID: ")

    attendance = load_data(ATTENDANCE_FILE)

    total_classes = len(attendance)
    present = len([a for a in attendance if a["student_id"] == student_id])

    if total_classes > 0:
        percentage = (present / total_classes) * 100
        print(f"Attendance Percentage: {percentage:.2f}%")
    else:
        print("No Attendance Records Found")

# Main Menu
while True:
    print("""
===== SMART ATTENDANCE MANAGEMENT SYSTEM =====

1. Add Student
2. Mark Attendance
3. View Students
4. View Attendance
5. Attendance Percentage
6. Exit

=============================================
""")

    choice = input("Enter Choice: ")

    if choice == "1":
        add_student()

    elif choice == "2":
        mark_attendance()

    elif choice == "3":
        view_students()

    elif choice == "4":
        view_attendance()

    elif choice == "5":
        attendance_percentage()

    elif choice == "6":
        print("Thank You!")
        break

    else:
        print("Invalid Choice!")