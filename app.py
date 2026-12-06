
from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3

app = Flask(__name__)

# Secret key
app.secret_key = "student_management_secret_key_2026"


# Database connection
def get_db():
    conn = sqlite3.connect("students.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database tables and login accounts
def create_tables():
    conn = get_db()
    cursor = conn.cursor()

    # Students table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            rollno TEXT NOT NULL,
            admission TEXT NOT NULL,
            branch TEXT NOT NULL,
            department TEXT NOT NULL
        )
    """)

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Multiple login accounts
    users = [
        ("kusuma", "kusuma123"),
        ("littu", "littu123"),
        ("suma", "suma123"),
        ("school", "school123")
    ]

    for username, password in users:
        cursor.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        )

        existing_user = cursor.fetchone()

        hashed_password = generate_password_hash(password)

        if existing_user:
            # Update password if account already exists
            cursor.execute("""
                UPDATE users
                SET password = ?
                WHERE username = ?
            """, (hashed_password, username))
        else:
            # Create new account
            cursor.execute("""
                INSERT INTO users (username, password)
                VALUES (?, ?)
            """, (username, hashed_password))

    conn.commit()
    conn.close()


# Login required decorator
def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")

        return function(*args, **kwargs)

    return wrapper


# Login page
@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect("/")

    error = ""

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"]

        conn = get_db()

        user = conn.execute("""
            SELECT * FROM users
            WHERE username = ?
        """, (username,)).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):

            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]

            return redirect("/")

        else:
            error = "Invalid username or password!"

    return render_template("login.html", error=error)


# Logout
@app.route("/logout")
@login_required
def logout():

    session.clear()

    return redirect("/login")


# Home page
@app.route("/")
@login_required
def index():

    conn = get_db()

    students = conn.execute("""
        SELECT * FROM students
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        students=students,
        username=session.get("username")
    )


# Add student
@app.route("/add", methods=["GET", "POST"])
@login_required
def add():

    if request.method == "POST":

        name = request.form["name"].strip()
        rollno = request.form["rollno"].strip()
        admission = request.form["admission"].strip()
        branch = request.form["branch"].strip()
        department = request.form["department"].strip()

        if not all([name, rollno, admission, branch, department]):
            return "Please fill in all fields.", 400

        conn = get_db()

        conn.execute("""
            INSERT INTO students
            (name, rollno, admission, branch, department)
            VALUES (?, ?, ?, ?, ?)
        """, (name, rollno, admission, branch, department))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("add.html")


# Search student
@app.route("/search", methods=["POST"])
@login_required
def search():

    keyword = request.form["keyword"].strip()

    conn = get_db()

    students = conn.execute("""
        SELECT * FROM students
        WHERE name LIKE ?
        OR rollno LIKE ?
        OR admission LIKE ?
        OR branch LIKE ?
        OR department LIKE ?
        ORDER BY id DESC
    """, tuple([f"%{keyword}%"] * 5)).fetchall()

    conn.close()

    return render_template(
        "index.html",
        students=students,
        username=session.get("username"),
        keyword=keyword
    )


# Edit student
@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit(id):

    conn = get_db()

    student = conn.execute("""
        SELECT * FROM students
        WHERE id = ?
    """, (id,)).fetchone()

    if student is None:
        conn.close()
        return "Student not found.", 404

    if request.method == "POST":

        name = request.form["name"].strip()
        rollno = request.form["rollno"].strip()
        admission = request.form["admission"].strip()
        branch = request.form["branch"].strip()
        department = request.form["department"].strip()

        if not all([name, rollno, admission, branch, department]):
            conn.close()
            return "Please fill in all fields.", 400

        conn.execute("""
            UPDATE students
            SET name = ?,
                rollno = ?,
                admission = ?,
                branch = ?,
                department = ?
            WHERE id = ?
        """, (name, rollno, admission, branch, department, id))

        conn.commit()
        conn.close()

        return redirect("/")

    conn.close()

    return render_template("edit.html", student=student)


# Delete student
@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete(id):

    conn = get_db()

    conn.execute("""
        DELETE FROM students
        WHERE id = ?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/")


# Run application
if __name__ == "__main__":

    create_tables()

    app.run(debug=True)
