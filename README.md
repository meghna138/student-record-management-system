# Student Record Management System

A web application to manage student records, built with Python and Flask.  
Developed as a personal project by [Meghna Shinde](https://github.com/meghna138).

---

## Features

- **Add / Edit / Delete** student records
- **Search** students by name or email
- **View course enrollments** per student
- **Department report** with total students and average year of study (uses SQL `GROUP BY`)
- **Audit log** that tracks every deletion with student name, ID, and timestamp
- Flash messages for all user actions (add, edit, delete)

---

## Tech Stack

| Layer     | Technology                        |
|-----------|-----------------------------------|
| Backend   | Python, Flask                     |
| Database  | SQLite (via Python's built-in `sqlite3`) |
| Frontend  | HTML5, CSS3, Jinja2 templates     |
| Other     | Foreign keys, SQL JOIN, GROUP BY  |

---

## Database Schema

5 tables connected with foreign keys:

```
departments ──< students ──< enrollments >── courses
                    │
                audit_log  (deletion log)
```

---

## How to Run Locally

**1. Clone the repository**
```bash
git clone https://github.com/meghna138/student-record-management-system.git
cd student-record-management-system
```

**2. Create a virtual environment (optional but recommended)**
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Run the app**
```bash
python app.py
```

**5. Open in browser**
```
http://127.0.0.1:5000
```

> The database (`isbm.db`) is created automatically on first run with sample data.

---

## Project Structure

```
student-record-management-system/
├── app.py               # Flask routes and database logic
├── schema.sql           # Full SQL schema (for reference)
├── requirements.txt     
├── .gitignore           
└── templates/
    ├── base.html        # Shared layout
    ├── index.html       # Student list + search
    ├── add.html         # Add student form
    ├── edit.html        # Edit student form
    ├── enrollments.html # Course enrollments per student
    └── report.html      # Department report
```

---

## Author

**Meghna Shinde**  
B.E. Computer Engineering — ISBM College of Engineering, Pune  
[GitHub](https://github.com/meghna138) · [meghna138000@gmail.com](mailto:meghna138000@gmail.com)
