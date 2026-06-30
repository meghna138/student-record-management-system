from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates'))
app.secret_key = 'isbm_secret_key_2025'

DB_PATH = os.path.join(os.path.dirname(__file__), 'isbm.db')

# ──────────────────────────────────────────────
# DB CONNECTION
# ──────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # lets us use column names like dict
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

# ──────────────────────────────────────────────
# CREATE TABLES + SEED DATA (runs once)
# ──────────────────────────────────────────────
def init_db():
    if os.path.exists(DB_PATH):
        return   # already initialised, skip

    conn = get_db()
    c = conn.cursor()

    # --- Tables ---
    c.executescript("""
        CREATE TABLE IF NOT EXISTS departments (
            dept_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            dept_name TEXT NOT NULL UNIQUE,
            hod       TEXT
        );

        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            email      TEXT NOT NULL UNIQUE,
            phone      TEXT,
            dept_id    INTEGER,
            year       INTEGER CHECK(year BETWEEN 1 AND 4),
            dob        TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
        );

        CREATE TABLE IF NOT EXISTS courses (
            course_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            credits     INTEGER DEFAULT 3,
            dept_id     INTEGER,
            FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
        );

        CREATE TABLE IF NOT EXISTS enrollments (
            enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id    INTEGER NOT NULL,
            course_id     INTEGER NOT NULL,
            grade         TEXT,
            semester      TEXT,
            FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
            FOREIGN KEY (course_id)  REFERENCES courses(course_id)   ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            log_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            action      TEXT,
            description TEXT,
            log_time    TEXT DEFAULT (datetime('now'))
        );
    """)

    # --- Seed: Departments ---
    c.executemany("INSERT OR IGNORE INTO departments (dept_name, hod) VALUES (?,?)", [
        ('Computer Science',                    'Dr. A. Sharma'),
        ('Information Technology',              'Dr. B. Mehta'),
        ('Electronics',                         'Dr. C. Patil'),
        ('Artificial Intelligence & ML',        'Dr. D. Joshi'),
        ('Artificial Intelligence & Data Science', 'Dr. E. Kulkarni'),
        ('Mechanical Engineering',              'Dr. F. Desai'),
        ('Computer Engineering',                'Dr. G. Nair'),
    ])

    # --- Seed: Students ---
    c.executemany("""
        INSERT OR IGNORE INTO students (name, email, phone, dept_id, year, dob)
        VALUES (?,?,?,?,?,?)
    """, [
        ('Rahul Kumar', 'rahul@example.com', '9876543210', 1, 2, '2003-04-15'),
        ('Priya Patel', 'priya@example.com', '9123456780', 2, 3, '2002-08-22'),
        ('Amit Singh',  'amit@example.com',  '9988776655', 1, 1, '2004-01-10'),
        ('Sneha Rao',   'sneha@example.com',  '9090909090', 3, 4, '2001-06-30'),
        ('Arjun Verma', 'arjun@example.com',  '9871234567', 2, 2, '2003-11-05'),
    ])

    # --- Seed: Courses ---
    c.executemany("INSERT OR IGNORE INTO courses (course_name, credits, dept_id) VALUES (?,?,?)", [
        ('Database Management Systems', 4, 1),
        ('Data Structures',             4, 1),
        ('Web Technology',              3, 2),
        ('Operating Systems',           4, 1),
        ('Computer Networks',           3, 2),
    ])

    # --- Seed: Enrollments ---
    c.executemany("INSERT OR IGNORE INTO enrollments (student_id, course_id, grade, semester) VALUES (?,?,?,?)", [
        (1, 1, 'A',  'Sem-IV'),
        (1, 2, 'B+', 'Sem-III'),
        (2, 3, 'A+', 'Sem-V'),
        (3, 1, 'B',  'Sem-II'),
        (4, 4, 'A',  'Sem-VII'),
        (5, 5, 'B+', 'Sem-IV'),
    ])

    conn.commit()
    conn.close()
    print("✅ Database created and seeded successfully!")

# ── HOME: list all students ──────────────────
@app.route('/')
def index():
    db = get_db()
    students = db.execute("""
        SELECT s.student_id, s.name, s.email, s.phone,
               d.dept_name, s.year
        FROM students s
        LEFT JOIN departments d ON s.dept_id = d.dept_id
        ORDER BY s.student_id
    """).fetchall()
    db.close()
    return render_template('index.html', students=students, search_query='')

# ── ADD STUDENT ──────────────────────────────
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    db = get_db()
    departments = db.execute("SELECT * FROM departments").fetchall()

    if request.method == 'POST':
        name    = request.form['name']
        email   = request.form['email']
        phone   = request.form['phone']
        dept_id = request.form['dept_id']
        year    = request.form['year']
        dob     = request.form['dob']
        try:
            db.execute("""
                INSERT INTO students (name, email, phone, dept_id, year, dob)
                VALUES (?,?,?,?,?,?)
            """, (name, email, phone, dept_id, year, dob))
            db.commit()
            flash('Student added successfully!', 'success')
            db.close()
            return redirect(url_for('index'))
        except sqlite3.IntegrityError:
            flash('Error: Email already exists!', 'danger')

    db.close()
    return render_template('add.html', departments=departments)

# ── EDIT STUDENT ─────────────────────────────
@app.route('/edit/<int:sid>', methods=['GET', 'POST'])
def edit_student(sid):
    db = get_db()
    departments = db.execute("SELECT * FROM departments").fetchall()
    student = db.execute("SELECT * FROM students WHERE student_id=?", (sid,)).fetchone()

    if request.method == 'POST':
        name    = request.form['name']
        email   = request.form['email']
        phone   = request.form['phone']
        dept_id = request.form['dept_id']
        year    = request.form['year']
        dob     = request.form['dob']
        try:
            db.execute("""
                UPDATE students
                SET name=?, email=?, phone=?, dept_id=?, year=?, dob=?
                WHERE student_id=?
            """, (name, email, phone, dept_id, year, dob, sid))
            db.commit()
            flash('Student updated successfully!', 'success')
            db.close()
            return redirect(url_for('index'))
        except sqlite3.IntegrityError:
            flash('Error: Email already exists!', 'danger')

    db.close()
    return render_template('edit.html', student=student, departments=departments)

# ── DELETE STUDENT ───────────────────────────
@app.route('/delete/<int:sid>')
def delete_student(sid):
    db = get_db()
    # manually log to audit_log (SQLite has limited trigger support)
    student = db.execute("SELECT name FROM students WHERE student_id=?", (sid,)).fetchone()
    if student:
        db.execute("""
            INSERT INTO audit_log (action, description)
            VALUES ('DELETE', ?)
        """, (f"Student deleted: {student['name']} (ID:{sid})",))
    db.execute("DELETE FROM students WHERE student_id=?", (sid,))
    db.commit()
    db.close()
    flash('Student deleted successfully!', 'warning')
    return redirect(url_for('index'))

# ── SEARCH ───────────────────────────────────
@app.route('/search')
def search():
    query = request.args.get('q', '')
    db = get_db()
    results = db.execute("""
        SELECT s.student_id, s.name, s.email, s.phone,
               d.dept_name, s.year
        FROM students s
        LEFT JOIN departments d ON s.dept_id = d.dept_id
        WHERE s.name LIKE ? OR s.email LIKE ?
    """, (f'%{query}%', f'%{query}%')).fetchall()
    db.close()
    return render_template('index.html', students=results, search_query=query)

# ── ENROLLMENTS ──────────────────────────────
@app.route('/enrollments/<int:sid>')
def enrollments(sid):
    db = get_db()
    student = db.execute(
        "SELECT name FROM students WHERE student_id=?", (sid,)
    ).fetchone()
    courses = db.execute("""
        SELECT c.course_name, c.credits, e.grade, e.semester
        FROM enrollments e
        JOIN courses c ON e.course_id = c.course_id
        WHERE e.student_id = ?
    """, (sid,)).fetchall()
    db.close()
    return render_template('enrollments.html', student=student, courses=courses)

# ── REPORT ───────────────────────────────────
@app.route('/report')
def report():
    db = get_db()
    dept_stats = db.execute("""
        SELECT d.dept_name,
               COUNT(s.student_id) AS total_students,
               AVG(s.year)         AS avg_year
        FROM departments d
        LEFT JOIN students s ON d.dept_id = s.dept_id
        GROUP BY d.dept_name
        HAVING COUNT(s.student_id) >= 0
    """).fetchall()
    db.close()
    return render_template('report.html', dept_stats=dept_stats)

# ─────────────────────────────────────────────
if __name__ == '__main__':
    init_db()      # create DB + seed data on first run
    app.run(debug=True)
