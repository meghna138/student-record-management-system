-- ============================================================
-- Student Record Management System - Database Schema
-- ISBM College of Engineering | 2025-26
-- ============================================================

CREATE DATABASE IF NOT EXISTS isbm_db;
USE isbm_db;

-- Table 1: Departments
CREATE TABLE IF NOT EXISTS departments (
    dept_id   INT AUTO_INCREMENT PRIMARY KEY,
    dept_name VARCHAR(100) NOT NULL UNIQUE,
    hod       VARCHAR(100)
);

-- Table 2: Students
CREATE TABLE IF NOT EXISTS students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(100) NOT NULL UNIQUE,
    phone      VARCHAR(15),
    dept_id    INT,
    year       INT CHECK (year BETWEEN 1 AND 4),
    dob        DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE SET NULL
);

-- Table 3: Courses
CREATE TABLE IF NOT EXISTS courses (
    course_id   INT AUTO_INCREMENT PRIMARY KEY,
    course_name VARCHAR(150) NOT NULL,
    credits     INT DEFAULT 3,
    dept_id     INT,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE SET NULL
);

-- Table 4: Enrollments
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id    INT NOT NULL,
    course_id     INT NOT NULL,
    grade         CHAR(2),
    semester      VARCHAR(20),
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id)  REFERENCES courses(course_id)  ON DELETE CASCADE
);

-- Table 5: Audit Log (for trigger)
CREATE TABLE IF NOT EXISTS audit_log (
    log_id      INT AUTO_INCREMENT PRIMARY KEY,
    action      VARCHAR(50),
    description TEXT,
    log_time    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- Seed Data
-- ============================================================
INSERT INTO departments (dept_name, hod) VALUES
('Computer Science',                       'Dr. A. Sharma'),
('Information Technology',                 'Dr. B. Mehta'),
('Electronics',                            'Dr. C. Patil'),
('Artificial Intelligence & ML',           'Dr. D. Joshi'),
('Artificial Intelligence & Data Science', 'Dr. E. Kulkarni'),
('Mechanical Engineering',                 'Dr. F. Desai'),
('Computer Engineering',                   'Dr. G. Nair');

INSERT INTO students (name, email, phone, dept_id, year, dob) VALUES
('Rahul Kumar',  'rahul@example.com',  '9876543210', 1, 2, '2003-04-15'),
('Priya Patel',  'priya@example.com',  '9123456780', 2, 3, '2002-08-22'),
('Amit Singh',   'amit@example.com',   '9988776655', 1, 1, '2004-01-10'),
('Sneha Rao',    'sneha@example.com',  '9090909090', 3, 4, '2001-06-30'),
('Arjun Verma',  'arjun@example.com',  '9871234567', 2, 2, '2003-11-05');

INSERT INTO courses (course_name, credits, dept_id) VALUES
('Database Management Systems', 4, 1),
('Data Structures',             4, 1),
('Web Technology',              3, 2),
('Operating Systems',           4, 1),
('Computer Networks',           3, 2);

INSERT INTO enrollments (student_id, course_id, grade, semester) VALUES
(1, 1, 'A',  'Sem-IV'),
(1, 2, 'B+', 'Sem-III'),
(2, 3, 'A+', 'Sem-V'),
(3, 1, 'B',  'Sem-II'),
(4, 4, 'A',  'Sem-VII'),
(5, 5, 'B+', 'Sem-IV');

-- ============================================================
-- Trigger: log every student deletion into audit_log
-- ============================================================
DELIMITER $$
CREATE TRIGGER after_student_delete
AFTER DELETE ON students
FOR EACH ROW
BEGIN
    INSERT INTO audit_log (action, description)
    VALUES ('DELETE', CONCAT('Student deleted: ', OLD.name, ' (ID:', OLD.student_id, ')'));
END $$
DELIMITER ;

-- ============================================================
-- Stored Procedure: get student + enrollment count
-- ============================================================
DELIMITER $$
CREATE PROCEDURE GetStudentReport(IN sid INT)
BEGIN
    SELECT s.student_id, s.name, d.dept_name,
           COUNT(e.enrollment_id) AS total_courses
    FROM students s
    LEFT JOIN departments d ON s.dept_id = d.dept_id
    LEFT JOIN enrollments e ON s.student_id = e.student_id
    WHERE s.student_id = sid
    GROUP BY s.student_id, s.name, d.dept_name;
END $$
DELIMITER ;

-- ============================================================
-- View: full student details
-- ============================================================
CREATE OR REPLACE VIEW student_details AS
SELECT s.student_id, s.name, s.email, s.phone,
       d.dept_name, s.year, s.dob
FROM students s
LEFT JOIN departments d ON s.dept_id = d.dept_id;
