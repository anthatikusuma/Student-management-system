from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

DATABASE = "students.db"


def create_table():
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        rollno TEXT,
        admission TEXT,
        branch TEXT,
        department TEXT
    )
    """)

    conn.commit()
    conn.close()


create_table()


@app.route('/')
def home():

    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")
    students = cur.fetchall()

    conn.close()

    return render_template("index.html", students=students)


@app.route('/add', methods=['GET', 'POST'])
def add():

    if request.method == "POST":

        name = request.form['name']
        rollno = request.form['rollno']
        admission = request.form['admission']
        branch = request.form['branch']
        department = request.form['department']

        conn = sqlite3.connect(DATABASE)
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO students(name,rollno,admission,branch,department)
        VALUES(?,?,?,?,?)
        """, (name, rollno, admission, branch, department))

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template("add.html")


@app.route('/search', methods=['POST'])
def search():

    keyword = request.form['keyword']

    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()

    cur.execute("""
    SELECT * FROM students
    WHERE
    name LIKE ?
    OR rollno LIKE ?
    OR admission LIKE ?
    """, ('%' + keyword + '%',
          '%' + keyword + '%',
          '%' + keyword + '%'))

    students = cur.fetchall()

    conn.close()

    return render_template("index.html", students=students)


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()

    if request.method == "POST":

        name = request.form['name']
        rollno = request.form['rollno']
        admission = request.form['admission']
        branch = request.form['branch']
        department = request.form['department']

        cur.execute("""
        UPDATE students
        SET
        name=?,
        rollno=?,
        admission=?,
        branch=?,
        department=?
        WHERE id=?
        """, (name, rollno, admission, branch, department, id))

        conn.commit()
        conn.close()

        return redirect('/')

    cur.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cur.fetchone()

    conn.close()

    return render_template("edit.html", student=student)


@app.route('/delete/<int:id>')
def delete(id):

    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()

    cur.execute("DELETE FROM students WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)