
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import re

app = Flask(__name__)
app.secret_key = "student_management_secret_key"

DATABASE = "database.db"


# Database connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            course TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)
    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    conn = get_db_connection()
    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("index.html", students=students)


# Add student
@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        age = request.form.get("age", "").strip()
        course = request.form.get("course", "").strip()
        email = request.form.get("email", "").strip()

        if not name or not age or not course or not email:
            flash("All fields are required!", "error")
            return redirect(url_for("add_student"))

        if not re.fullmatch(r"[A-Za-z ]{2,50}", name):
            flash("Please enter a valid name.", "error")
            return redirect(url_for("add_student"))

        if not age.isdigit() or not 16 <= int(age) <= 100:
            flash("Age must be between 16 and 100.", "error")
            return redirect(url_for("add_student"))

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Please enter a valid email.", "error")
            return redirect(url_for("add_student"))

        conn = get_db_connection()

        try:
            conn.execute(
                "INSERT INTO students (name, age, course, email) VALUES (?, ?, ?, ?)",
                (name, int(age), course, email)
            )
            conn.commit()
            flash("Student added successfully!", "success")

        except sqlite3.IntegrityError:
            flash("Email already exists!", "error")

        except sqlite3.Error:
            flash("Database error occurred.", "error")

        finally:
            conn.close()

        return redirect(url_for("home"))

    return render_template("add_student.html")


# Edit student
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    conn = get_db_connection()
    student = conn.execute(
        "SELECT * FROM students WHERE id = ?", (id,)
    ).fetchone()

    if student is None:
        conn.close()
        flash("Student not found!", "error")
        return redirect(url_for("home"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        age = request.form.get("age", "").strip()
        course = request.form.get("course", "").strip()
        email = request.form.get("email", "").strip()

        if not name or not age or not course or not email:
            flash("All fields are required!", "error")
        elif not re.fullmatch(r"[A-Za-z ]{2,50}", name):
            flash("Please enter a valid name.", "error")
        elif not age.isdigit() or not 16 <= int(age) <= 100:
            flash("Invalid age!", "error")
        elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Invalid email!", "error")
        else:
            try:
                conn.execute(
                    """UPDATE students
                    SET name=?, age=?, course=?, email=?
                    WHERE id=?""",
                    (name, int(age), course, email, id)
                )
                conn.commit()
                flash("Student updated successfully!", "success")
                conn.close()
                return redirect(url_for("home"))

            except sqlite3.IntegrityError:
                flash("Email already exists!", "error")
            except sqlite3.Error:
                flash("Database error occurred.", "error")

    conn.close()
    return render_template("edit_student.html", student=student)


# Delete student
@app.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):
    conn = get_db_connection()

    try:
        cursor = conn.execute(
            "DELETE FROM students WHERE id = ?", (id,)
        )
        conn.commit()

        if cursor.rowcount == 0:
            flash("Student not found!", "error")
        else:
            flash("Student deleted successfully!", "success")

    except sqlite3.Error:
        flash("Unable to delete student.", "error")

    finally:
        conn.close()

    return redirect(url_for("home"))


# 404 error handling
@app.errorhandler(404)
def page_not_found(error):
    return "404 - Page Not Found", 404


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
