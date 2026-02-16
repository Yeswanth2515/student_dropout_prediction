from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "dropout_secret_key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "student_dropout.db")


# ==================================================
# LOGIN
# ==================================================
@app.route("/", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT role FROM users WHERE username=? AND password=?",
            (username, password)
        )
        result = cursor.fetchone()
        conn.close()

        if result:
            session["username"] = username
            session["role"] = result[0]

            if result[0] == "admin":
                return redirect("/admin")
            elif result[0] == "teacher":
                return redirect("/teacher")
            elif result[0] == "student":
                return redirect("/student")
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)


# ==================================================
# ADMIN DASHBOARD
# ==================================================
@app.route("/admin")
def admin_dashboard():
    if session.get("role") != "admin":
        return redirect("/")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT user_id, username FROM users WHERE role='teacher'")
    teachers = cursor.fetchall()

    cursor.execute("SELECT student_id, name FROM students")
    students = cursor.fetchall()

    conn.close()

    return render_template("admin.html", teachers=teachers, students=students)


@app.route("/admin/assign", methods=["POST"])
def assign_mentor():
    if session.get("role") != "admin":
        return redirect("/")

    student_id = request.form["student_id"]
    mentor_id = request.form["mentor_id"]

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM mentor_assignment WHERE student_id=?", (student_id,))
    cursor.execute(
        "INSERT INTO mentor_assignment (mentor_id, student_id) VALUES (?, ?)",
        (mentor_id, student_id)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")


# ==================================================
# TEACHER DASHBOARD
# ==================================================
@app.route("/teacher")
def teacher_dashboard():
    if session.get("role") != "teacher":
        return redirect("/")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT user_id FROM users WHERE username=?",
        (session["username"],)
    )
    teacher_id = cursor.fetchone()[0]

    cursor.execute("""
        SELECT s.student_id, s.name, dp.risk_level
        FROM mentor_assignment m
        JOIN students s ON m.student_id = s.student_id
        LEFT JOIN dropout_prediction dp ON dp.student_id = s.student_id
        WHERE m.mentor_id = ?
        GROUP BY s.student_id
    """, (teacher_id,))

    students = cursor.fetchall()
    conn.close()

    return render_template("teacher.html", students=students)


# ==================================================
# STUDENT DETAILS (Teacher View)
# ==================================================
@app.route("/teacher/student/<student_id>")
def view_student_details(student_id):
    if session.get("role") != "teacher":
        return redirect("/")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT student_id, name, department, year, distance FROM students WHERE student_id=?",
        (student_id,)
    )
    student = cursor.fetchone()

    cursor.execute("""
        SELECT semester, attendance_percentage, gpa, backlogs
        FROM semester_academic_record
        WHERE student_id=?
        ORDER BY semester
    """, (student_id,))
    semesters = cursor.fetchall()

    cursor.execute("""
        SELECT note, semester, created_at
        FROM mentor_notes
        WHERE student_id=?
        ORDER BY created_at DESC
    """, (student_id,))
    mentor_notes = cursor.fetchall()

    cursor.execute("""
        SELECT dropout_probability, risk_level
        FROM dropout_prediction
        WHERE student_id=?
        ORDER BY prediction_date DESC
        LIMIT 1
    """, (student_id,))
    prediction = cursor.fetchone()

    conn.close()

    semester_numbers = [s[0] for s in semesters]
    attendance_values = [s[1] for s in semesters]
    gpa_values = [s[2] for s in semesters]

    # Risk explanation
    risk_reasons = []
    if attendance_values and attendance_values[-1] < attendance_values[0]:
        risk_reasons.append("Declining attendance trend")
    if gpa_values and gpa_values[-1] < gpa_values[0]:
        risk_reasons.append("Declining GPA trend")
    if student[4] and student[4] > 20:
        risk_reasons.append("Long distance from college")

    if not risk_reasons:
        risk_reasons.append("No major risk indicators observed")

    return render_template(
        "student_detail.html",
        student=student,
        semesters=semesters,
        semester_numbers=semester_numbers,
        attendance_values=attendance_values,
        gpa_values=gpa_values,
        prediction=prediction,
        risk_reasons=risk_reasons,
        mentor_notes=mentor_notes
    )


# ==================================================
# ADD MENTOR NOTE
# ==================================================
@app.route("/teacher/add_note", methods=["POST"])
def add_mentor_note():
    if session.get("role") != "teacher":
        return redirect("/")

    student_id = request.form["student_id"]
    semester = request.form["semester"]
    note = request.form["note"]

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT user_id FROM users WHERE username=?",
        (session["username"],)
    )
    mentor_id = cursor.fetchone()[0]

    cursor.execute("""
        INSERT INTO mentor_notes (student_id, mentor_id, semester, note)
        VALUES (?, ?, ?, ?)
    """, (student_id, mentor_id, semester, note))

    conn.commit()
    conn.close()

    return redirect(f"/teacher/student/{student_id}")


# ==================================================
# STUDENT DASHBOARD (Self View)
# ==================================================
@app.route("/student")
def student_dashboard():
    if session.get("role") != "student":
        return redirect("/")

    student_id = session["username"]

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT student_id, name, department, year, distance FROM students WHERE student_id=?",
        (student_id,)
    )
    student = cursor.fetchone()

    cursor.execute("""
        SELECT semester, attendance_percentage, gpa, backlogs
        FROM semester_academic_record
        WHERE student_id=?
        ORDER BY semester
    """, (student_id,))
    semesters = cursor.fetchall()

    cursor.execute("""
        SELECT note, semester, created_at
        FROM mentor_notes
        WHERE student_id=?
        ORDER BY created_at DESC
    """, (student_id,))
    mentor_notes = cursor.fetchall()

    cursor.execute("""
        SELECT dropout_probability, risk_level
        FROM dropout_prediction
        WHERE student_id=?
        ORDER BY prediction_date DESC
        LIMIT 1
    """, (student_id,))
    prediction = cursor.fetchone()

    conn.close()

    semester_numbers = [s[0] for s in semesters]
    attendance_values = [s[1] for s in semesters]
    gpa_values = [s[2] for s in semesters]

    return render_template(
        "student_detail.html",
        student=student,
        semesters=semesters,
        semester_numbers=semester_numbers,
        attendance_values=attendance_values,
        gpa_values=gpa_values,
        prediction=prediction,
        risk_reasons=[],
        mentor_notes=mentor_notes
    )


# ==================================================
# LOGOUT
# ==================================================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
