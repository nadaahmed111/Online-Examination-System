from flask import Flask, jsonify, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import psycopg
import os
from psycopg.errors import UniqueViolation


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
@app.route("/instructor/exams", methods=["POST"])
@role_required("instructor")
def create_exam():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    title = data.get("title")
    description = data.get("description", "")
    duration = data.get("duration_minutes")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Title is required"}), 400

    title = title.strip()

    if len(title) > 200:
        return jsonify({"error": "Title is too long"}), 400

    if not isinstance(description, str):
        return jsonify({"error": "Invalid description"}), 400

    if type(duration) is not int or duration <= 0:
        return jsonify({"error": "Invalid duration"}), 400

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    INSERT INTO exams
                    (title, description, instructor_id,
                     duration_minutes, status, is_published)
                    VALUES (%s, %s, %s, %s, 'draft', FALSE)
                    RETURNING exam_id
                """, (
                    title,
                    description,
                    session["user_id"],
                    duration
                ))

                exam_id = cur.fetchone()[0]

    except UniqueViolation:
        return jsonify({
            "error": "Exam title already exists"
        }), 409

    return jsonify({
        "message": "Exam created successfully",
        "exam_id": exam_id,
        "title": title,
        "duration_minutes": duration,
        "status": "draft"
    }), 201
@app.route("/instructor/exams/<int:exam_id>/questions",
           methods=["POST"])
@role_required("instructor")
def add_question(exam_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    required_fields = [
        "question_text",
        "option_a",
        "option_b",
        "option_c",
        "option_d",
        "correct_answer"
    ]

    for field in required_fields:
        if not isinstance(data.get(field), str) or not data[field].strip():
            return jsonify({
                "error": f"{field} is required"
            }), 400

    correct_answer = data["correct_answer"].strip().upper()

    if correct_answer not in ("A", "B", "C", "D"):
        return jsonify({"error": "Invalid correct answer"}), 400

    topic = data.get("topic")
    difficulty = data.get("difficulty")
    explanation = data.get("explanation")

    if topic is not None and (
        not isinstance(topic, str) or len(topic) > 100
    ):
        return jsonify({"error": "Invalid topic"}), 400

    if difficulty not in (None, "easy", "medium", "hard"):
        return jsonify({"error": "Invalid difficulty"}), 400

    if explanation is not None and not isinstance(explanation, str):
        return jsonify({"error": "Invalid explanation"}), 400

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    SELECT status
                    FROM exams
                    WHERE exam_id = %s
                    AND instructor_id = %s
                    FOR UPDATE
                """, (exam_id, session["user_id"]))

                exam = cur.fetchone()

                if not exam:
                    return jsonify({
                        "error": "Exam not found"
                    }), 404

                if exam[0] != "draft":
                    return jsonify({
                        "error": "Only draft exams can be edited"
                    }), 409

                cur.execute("""
                    SELECT 1 FROM submissions
                    WHERE exam_id = %s
                    UNION ALL
                    SELECT 1 FROM exam_attempts
                    WHERE exam_id = %s
                    LIMIT 1
                """, (exam_id, exam_id))

                if cur.fetchone():
                    return jsonify({
                        "error": "Exam already has student activity"
                    }), 409

                cur.execute("""
                    INSERT INTO questions
                    (exam_id, question_text,
                     option_a, option_b, option_c, option_d,
                     correct_answer, topic, difficulty, explanation)
                    VALUES (%s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s)
                    RETURNING question_id
                """, (
                    exam_id,
                    data["question_text"].strip(),
                    data["option_a"].strip(),
                    data["option_b"].strip(),
                    data["option_c"].strip(),
                    data["option_d"].strip(),
                    correct_answer,
                    topic,
                    difficulty,
                    explanation
                ))

                question_id = cur.fetchone()[0]

    except UniqueViolation:
        return jsonify({
            "error": "Question already exists in this exam"
        }), 409

    return jsonify({
        "message": "Question added successfully",
        "question_id": question_id,
        "exam_id": exam_id
    }), 201
@app.route(
    "/instructor/exams/<int:exam_id>/questions/<int:question_id>",
    methods=["PUT"]
)
@role_required("instructor")
def edit_question(exam_id, question_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    required_fields = [
        "question_text",
        "option_a",
        "option_b",
        "option_c",
        "option_d",
        "correct_answer"
    ]

    for field in required_fields:
        if not isinstance(data.get(field), str) or not data[field].strip():
            return jsonify({
                "error": f"{field} is required"
            }), 400

    correct_answer = data["correct_answer"].strip().upper()

    if correct_answer not in ("A", "B", "C", "D"):
        return jsonify({"error": "Invalid correct answer"}), 400

    topic = data.get("topic")
    difficulty = data.get("difficulty")
    explanation = data.get("explanation")

    if topic is not None and (
        not isinstance(topic, str) or len(topic) > 100
    ):
        return jsonify({"error": "Invalid topic"}), 400

    if difficulty not in (None, "easy", "medium", "hard"):
        return jsonify({"error": "Invalid difficulty"}), 400

    if explanation is not None and not isinstance(explanation, str):
        return jsonify({"error": "Invalid explanation"}), 400

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    SELECT status
                    FROM exams
                    WHERE exam_id = %s
                    AND instructor_id = %s
                    FOR UPDATE
                """, (exam_id, session["user_id"]))

                exam = cur.fetchone()

                if not exam:
                    return jsonify({"error": "Exam not found"}), 404

                if exam[0] != "draft":
                    return jsonify({
                        "error": "Only draft exams can be edited"
                    }), 409

                cur.execute("""
                    SELECT 1 FROM submissions
                    WHERE exam_id = %s
                    UNION ALL
                    SELECT 1 FROM exam_attempts
                    WHERE exam_id = %s
                    LIMIT 1
                """, (exam_id, exam_id))

                if cur.fetchone():
                    return jsonify({
                        "error": "Exam already has student activity"
                    }), 409

                cur.execute("""
                    UPDATE questions
                    SET question_text = %s,
                        option_a = %s,
                        option_b = %s,
                        option_c = %s,
                        option_d = %s,
                        correct_answer = %s,
                        topic = %s,
                        difficulty = %s,
                        explanation = %s
                    WHERE question_id = %s
                    AND exam_id = %s
                    RETURNING question_id
                """, (
                    data["question_text"].strip(),
                    data["option_a"].strip(),
                    data["option_b"].strip(),
                    data["option_c"].strip(),
                    data["option_d"].strip(),
                    correct_answer,
                    topic,
                    difficulty,
                    explanation,
                    question_id,
                    exam_id
                ))

                if not cur.fetchone():
                    return jsonify({
                        "error": "Question not found"
                    }), 404

    except UniqueViolation:
        return jsonify({
            "error": "Question already exists in this exam"
        }), 409

    return jsonify({
        "message": "Question updated successfully",
        "question_id": question_id,
        "exam_id": exam_id
    }), 200
@app.route(
    "/instructor/exams/<int:exam_id>/questions/<int:question_id>",
    methods=["DELETE"]
)
@role_required("instructor")
def delete_question(exam_id, question_id):

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT status
                FROM exams
                WHERE exam_id = %s
                AND instructor_id = %s
                FOR UPDATE
            """, (exam_id, session["user_id"]))

            exam = cur.fetchone()

            if not exam:
                return jsonify({
                    "error": "Exam not found"
                }), 404

            if exam[0] != "draft":
                return jsonify({
                    "error": "Only draft exams can be edited"
                }), 409

            cur.execute("""
                SELECT 1 FROM submissions
                WHERE exam_id = %s
                UNION ALL
                SELECT 1 FROM exam_attempts
                WHERE exam_id = %s
                LIMIT 1
            """, (exam_id, exam_id))

            if cur.fetchone():
                return jsonify({
                    "error": "Exam already has student activity"
                }), 409

            cur.execute("""
                DELETE FROM questions
                WHERE question_id = %s
                AND exam_id = %s
                RETURNING question_id
            """, (question_id, exam_id))

            if not cur.fetchone():
                return jsonify({
                    "error": "Question not found"
                }), 404

    return jsonify({
        "message": "Question deleted successfully",
        "question_id": question_id,
        "exam_id": exam_id
    }), 200
@app.route("/instructor/exams/<int:exam_id>/publish",
           methods=["POST"])
@role_required("instructor")
def publish_exam(exam_id):

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT status, duration_minutes
                FROM exams
                WHERE exam_id = %s
                AND instructor_id = %s
                FOR UPDATE
            """, (exam_id, session["user_id"]))

            exam = cur.fetchone()

            if not exam:
                return jsonify({
                    "error": "Exam not found"
                }), 404

            if exam[0] != "draft":
                return jsonify({
                    "error": "Only draft exams can be published"
                }), 409

            if exam[1] is None or exam[1] <= 0:
                return jsonify({
                    "error": "Invalid exam duration"
                }), 400

            cur.execute("""
                SELECT COUNT(*)
                FROM questions
                WHERE exam_id = %s
            """, (exam_id,))

            question_count = cur.fetchone()[0]

            if question_count == 0:
                return jsonify({
                    "error": "Exam must contain at least one question"
                }), 400

            cur.execute("""
                UPDATE exams
                SET status = 'published',
                    is_published = TRUE
                WHERE exam_id = %s
            """, (exam_id,))

    return jsonify({
        "message": "Exam published successfully",
        "exam_id": exam_id,
        "status": "published",
        "question_count": question_count
    }), 200
@app.route("/instructor/exams/<int:exam_id>/close",
           methods=["POST"])
@role_required("instructor")
def close_exam(exam_id):

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT status
                FROM exams
                WHERE exam_id = %s
                AND instructor_id = %s
                FOR UPDATE
            """, (exam_id, session["user_id"]))

            exam = cur.fetchone()

            if not exam:
                return jsonify({
                    "error": "Exam not found"
                }), 404

            if exam[0] != "published":
                return jsonify({
                    "error": "Only published exams can be closed"
                }), 409

            cur.execute("""
                UPDATE exams
                SET status = 'closed',
                    is_published = FALSE
                WHERE exam_id = %s
            """, (exam_id,))

    return jsonify({
        "message": "Exam closed successfully",
        "exam_id": exam_id,
        "status": "closed"
    }), 200
@app.route("/instructor/exams/<int:exam_id>/submissions")
@role_required("instructor")
def exam_submissions(exam_id):

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT exam_id
                FROM exams
                WHERE exam_id = %s
                AND instructor_id = %s
            """, (exam_id, session["user_id"]))

            if not cur.fetchone():
                return jsonify({
                    "error": "Exam not found"
                }), 404

            cur.execute("""
                SELECT s.submission_id,
                       s.student_id,
                       st.student_name,
                       s.score,
                       s.total_questions,
                       s.submitted_at
                FROM submissions s
                JOIN students st
                    ON s.student_id = st.student_id
                WHERE s.exam_id = %s
                ORDER BY s.submission_id
            """, (exam_id,))

            results = cur.fetchall()

    return jsonify([
        {
            "submission_id": r[0],
            "student_id": r[1],
            "student_name": r[2],
            "score": r[3],
            "total_questions": r[4],
            "percentage": round(r[3] / r[4] * 100, 2),
            "submitted_at": r[5]
        }
        for r in results
    ]), 200
