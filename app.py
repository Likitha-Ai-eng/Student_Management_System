from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)


# Database creation and update
def create_database():

    conn = sqlite3.connect("students.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            course TEXT NOT NULL
        )
    """)

    columns = {
        "student_id": "TEXT",
        "gender": "TEXT",
        "dob": "TEXT",
        "college_name": "TEXT"
    }

    existing_columns = [
        row[1] for row in conn.execute(
            "PRAGMA table_info(students)"
        )
    ]

    for column, data_type in columns.items():

        if column not in existing_columns:

            conn.execute(
                f"ALTER TABLE students ADD COLUMN {column} {data_type}"
            )

    conn.commit()
    conn.close()


# First Page - Student Registration
@app.route("/")
def home():

    error = request.args.get("error")

    return render_template("index.html", error=error)


# Add Student Details
@app.route("/add", methods=["POST"])
def add_student():

    student_id = request.form["student_id"].strip()
    name = request.form["name"]
    gender = request.form["gender"]
    dob = request.form["dob"]
    email = request.form["email"]
    course = request.form["course"]
    college_name = request.form["college_name"]

    conn = sqlite3.connect("students.db")

    # Check duplicate Student ID
    existing = conn.execute(
        "SELECT 1 FROM students WHERE student_id = ?",
        (student_id,)
    ).fetchone()

    if existing:
        conn.close()
        return redirect("/?error=duplicate")

    conn.execute("""
        INSERT INTO students
        (student_id, name, gender, dob, email, course, college_name)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        student_id,
        name,
        gender,
        dob,
        email,
        course,
        college_name
    ))

    conn.commit()
    conn.close()

    return redirect("/records")


# Second Page - View Student Records and Search
@app.route("/records")
def view_students():

    search = request.args.get("search", "").strip()

    conn = sqlite3.connect("students.db")

    students = conn.execute("""
        SELECT student_id, name, gender, dob,
               email, course, college_name
        FROM students
        WHERE student_id LIKE ? OR name LIKE ?
        ORDER BY id DESC
    """, (
        "%" + search + "%",
        "%" + search + "%"
    )).fetchall()

    conn.close()

    return render_template(
        "students.html",
        students=students,
        search=search
    )


if __name__ == "__main__":

    create_database()

    app.run(debug=True)
