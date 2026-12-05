from flask import Flask, jsonify, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import psycopg
import os

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ["SECRET_KEY"],
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "true").lower() == "true"
)


def get_db_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "examrush-db"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "examrush_db"),
        user=os.getenv("DB_USER", "examrush_user"),
        password=os.environ["DB_PASSWORD"]
    )


@app.route("/")
def home():
    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("SELECT COUNT(*) FROM students")
            students = cur.fetchone()[0]

            cur.execute("SELECT COUNT(*) FROM exams")
            exams = cur.fetchone()[0]

            cur.execute("SELECT COUNT(*) FROM questions")
            questions = cur.fetchone()[0]

    return jsonify({
        "application": "ExamRush",
        "status": "Running",
        "database": "Connected",
        "students": students,
        "exams": exams,
        "questions": questions
    })


# Authentication and authorization

def role_required(role):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return jsonify({"error": "Login required"}), 401

            if session.get("role") != role:
                return jsonify({"error": "Access denied"}), 403

            return func(*args, **kwargs)
        return wrapper
    return decorator


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or request.form

    email = data.get("email")
    password = data.get("password")
    role = data.get("role")

    if not all(isinstance(v, str) and v
               for v in (email, password, role)):
        return jsonify({"error": "Missing login details"}), 400

    if role not in ("student", "instructor"):
        return jsonify({"error": "Invalid role"}), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            if role == "student":
                cur.execute("""
                    SELECT student_id, student_name, password_hash
                    FROM students
                    WHERE email = %s
                """, (email,))

            else:
                cur.execute("""
                    SELECT instructor_id, instructor_name, password_hash
                    FROM instructors
                    WHERE email = %s
                """, (email,))

            user = cur.fetchone()

    if not user or not user[2]:
        return jsonify({"error": "Invalid credentials"}), 401

    if not check_password_hash(user[2], password):
        return jsonify({"error": "Invalid credentials"}), 401

    session.clear()
    session["user_id"] = user[0]
    session["username"] = user[1]
    session["role"] = role

    return jsonify({
        "message": "Login successful",
        "username": user[1],
        "role": role
    })


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logout successful"})

# Instructor access

@app.route("/instructor/exams")
@role_required("instructor")
def instructor_exams():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT exam_id, title, status, duration_minutes
                FROM exams
                WHERE instructor_id = %s
                ORDER BY exam_id DESC
            """, (session["user_id"],))

            exams = cur.fetchall()

    return jsonify([
        {
            "exam_id": e[0],
            "title": e[1],
            "status": e[2],
            "duration_minutes": e[3]
        }
        for e in exams
    ])


@app.route("/instructor/results")
@role_required("instructor")
def instructor_results():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT s.submission_id, s.student_id,
                       e.title, s.score, s.total_questions
                FROM submissions s
                JOIN exams e ON s.exam_id = e.exam_id
                WHERE e.instructor_id = %s
            """, (session["user_id"],))

            results = cur.fetchall()

    return jsonify([
        {
            "submission_id": r[0],
            "student_id": r[1],
            "exam": r[2],
            "score": r[3],
            "total_questions": r[4]
        }
        for r in results
    ])


# Student access

@app.route("/student/results")
@role_required("student")
def student_results():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT s.submission_id, e.title,
                       s.score, s.total_questions,
                       s.submitted_at
                FROM submissions s
                JOIN exams e ON s.exam_id = e.exam_id
                WHERE s.student_id = %s
            """, (session["user_id"],))

            results = cur.fetchall()

    return jsonify([
        {
            "submission_id": r[0],
            "exam": r[1],
            "score": r[2],
            "total_questions": r[3],
            "submitted_at": r[4]
        }
        for r in results
    ])
