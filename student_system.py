import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

# ---------------- DATABASE ---------------- #
def connect_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="student_db"
        )
    except Exception as e:
        messagebox.showerror("DB Error", str(e))
        return None

# ---------------- FUNCTIONS ---------------- #
def add_student():
    if entry_name.get() == "" or entry_dept.get() == "":
        messagebox.showerror("Error", "Fill all fields")
        return

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Student (name, department) VALUES (%s, %s)",
        (entry_name.get(), entry_dept.get())
    )
    conn.commit()
    conn.close()

    messagebox.showinfo("Success", "Student Added")
    load_students()

def add_course():
    if entry_cname.get() == "" or entry_seats.get() == "":
        messagebox.showerror("Error", "Fill all fields")
        return

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO Course (course_name, seats) VALUES (%s, %s)",
        (entry_cname.get(), entry_seats.get())
    )

    conn.commit()
    conn.close()

    messagebox.showinfo("Success", "Course Added")
    load_courses()

def register_student():
    if student_combo.get() == "" or course_combo.get() == "":
        messagebox.showerror("Error", "Select student & course")
        return

    sid = student_combo.get().split(" - ")[0]
    cid = course_combo.get().split(" - ")[0]

    conn = connect_db()
    cursor = conn.cursor()

    # total seats
    cursor.execute("SELECT seats FROM Course WHERE course_id=%s", (cid,))
    seats = cursor.fetchone()[0]

    # registered count
    cursor.execute("SELECT COUNT(*) FROM Registration WHERE course_id=%s", (cid,))
    count = cursor.fetchone()[0]

    if count >= seats:
        messagebox.showerror("Full", "Course is Full")
        conn.close()
        return

    cursor.execute(
        "INSERT INTO Registration (student_id, course_id) VALUES (%s, %s)",
        (sid, cid)
    )
    conn.commit()
    conn.close()

    messagebox.showinfo("Success", "Registered Successfully")

def load_students():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT student_id, name FROM Student")
    data = cursor.fetchall()
    student_combo['values'] = [f"{i[0]} - {i[1]}" for i in data]
    conn.close()

# ✅ LOAD COURSES (NO SEATS IN DROPDOWN)
def load_courses():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT course_id, course_name FROM Course")
    data = cursor.fetchall()

    course_combo['values'] = [f"{i[0]} - {i[1]}" for i in data]

    conn.close()

# ✅ SHOW REMAINING SEATS (SEPARATE BUTTON)
def show_remaining_seats():
    if course_combo.get() == "":
        messagebox.showerror("Error", "Select a course first")
        return

    cid = course_combo.get().split(" - ")[0]

    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT 
                c.course_name,
                c.seats - COUNT(r.reg_id) AS seats_left
            FROM Course c
            LEFT JOIN Registration r 
                ON c.course_id = r.course_id
            WHERE c.course_id = %s
            GROUP BY c.course_id, c.course_name, c.seats
        """, (cid,))

        result = cursor.fetchone()

        if result:
            cname, seats_left = result
            messagebox.showinfo(
                "Remaining Seats",
                f"Course: {cname}\nSeats Left: {seats_left}"
            )
        else:
            messagebox.showerror("Error", "Course not found")

    except Exception as e:
        messagebox.showerror("Error", str(e))

    finally:
        conn.close()

def load_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT s.student_id, s.name, s.department, c.course_name
        FROM Student s
        JOIN Registration r ON s.student_id = r.student_id
        JOIN Course c ON r.course_id = c.course_id
    """)

    rows = cursor.fetchall()

    table.delete(*table.get_children())

    if not rows:
        messagebox.showinfo("Info", "No registered students")
        return

    for row in rows:
        table.insert("", tk.END, values=row)

    conn.close()

# ---------------- UI ---------------- #
root = tk.Tk()
root.title("Student Course Management System")
root.geometry("800x600")
root.configure(bg="#f4f6f7")

title = tk.Label(root, text="Student Course Management System",
                 font=("Arial", 18, "bold"), bg="#f4f6f7")
title.pack(pady=10)

# ---------- STUDENT ---------- #
frame_student = tk.LabelFrame(root, text="Add Student", padx=10, pady=10)
frame_student.pack(fill="x", padx=20, pady=5)

tk.Label(frame_student, text="Name").grid(row=0, column=0)
entry_name = tk.Entry(frame_student)
entry_name.grid(row=0, column=1)

tk.Label(frame_student, text="Department").grid(row=1, column=0)
entry_dept = tk.Entry(frame_student)
entry_dept.grid(row=1, column=1)

tk.Button(frame_student, text="Add Student", bg="#2ecc71", fg="white",
          command=add_student).grid(row=2, columnspan=2, pady=5)

# ---------- COURSE ---------- #
frame_course = tk.LabelFrame(root, text="Add Course", padx=10, pady=10)
frame_course.pack(fill="x", padx=20, pady=5)

tk.Label(frame_course, text="Course Name").grid(row=0, column=0)
entry_cname = tk.Entry(frame_course)
entry_cname.grid(row=0, column=1)

tk.Label(frame_course, text="Seats").grid(row=1, column=0)
entry_seats = tk.Entry(frame_course)
entry_seats.grid(row=1, column=1)

tk.Button(frame_course, text="Add Course", bg="#3498db", fg="white",
          command=add_course).grid(row=2, columnspan=2, pady=5)

# ---------- REGISTRATION ---------- #
frame_reg = tk.LabelFrame(root, text="Register Student", padx=10, pady=10)
frame_reg.pack(fill="x", padx=20, pady=5)

student_combo = ttk.Combobox(frame_reg, width=30)
student_combo.grid(row=0, column=0, padx=10)

course_combo = ttk.Combobox(frame_reg, width=30)
course_combo.grid(row=0, column=1, padx=10)

tk.Button(frame_reg, text="Register", bg="#e67e22", fg="white",
          command=register_student).grid(row=1, columnspan=2, pady=5)

# ✅ NEW BUTTON
tk.Button(frame_reg, text="Show Remaining Seats",
          command=show_remaining_seats).grid(row=2, columnspan=2, pady=5)

# ---------- LOAD BUTTON ---------- #
tk.Button(root, text="Load Data", bg="#34495e", fg="white",
          command=load_table).pack(pady=10)

# ---------- TABLE ---------- #
columns = ("Student ID", "Name", "Department", "Course")
table = ttk.Treeview(root, columns=columns, show="headings")

for col in columns:
    table.heading(col, text=col)
    table.column(col, width=180)

table.pack(pady=10)

# ---------- INITIAL LOAD ---------- #
load_students()
load_courses()

root.mainloop()