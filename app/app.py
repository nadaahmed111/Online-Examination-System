from flask import Flask, jsonify, request, session, render_template, redirect, url_for, abort
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import psycopg
import os
from psycopg.errors import UniqueViolation
from flask_wtf.csrf import CSRFProtect, generate_csrf, CSRFError

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ["SECRET_KEY"],
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "true").lower() == "true"
)
csrf = CSRFProtect(app)


from ai.rate_limit import allow_request

@app.route('/api/chatbot', methods=['POST'])
def chatbot_endpoint():
    from ai.chatbot import answer
    if 'user_id' not in session:
        return jsonify(success=False, error='Login required'), 401
    role = session.get('role')
    if role not in ('student', 'instructor'):
        return jsonify(success=False, error='Access denied'), 403
    data = request.get_json(silent=True)
    message = data.get('message') if isinstance(data, dict) else None
    if not isinstance(message, str) or not message.strip() or len(message) > 500:
        return jsonify(success=False, error='Enter a message of 1–500 characters.'), 400
    if not allow_request((role, session['user_id'])):
        return jsonify(success=False, error='Too many requests. Please try again shortly.'), 429
    try:
        response = jsonify(success=True, response=answer(message, role))
        response.headers['Cache-Control'] = 'no-store'
        return response
    except Exception:
        app.logger.warning('OES assistant provider unavailable')
        return jsonify(success=False, error='The assistant is temporarily unavailable.'), 503



@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    return jsonify({
        "error": "CSRF validation failed",
        "reason": error.description
    }), 400


@app.route("/csrf-token", methods=["GET"])
def get_csrf_token():
    response = jsonify({
        "csrf_token": generate_csrf()
    })
    response.headers["Cache-Control"] = "no-store"
    return response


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
    data = request.get_json(silent=True)

    if data is None:
        data = request.form

    if not hasattr(data, "get"):
        return jsonify({"error": "Invalid login details"}), 400

    email = data.get("email")
    password = data.get("password")

    if not all(isinstance(v, str) and v
               for v in (email, password)):
        return jsonify({"error": "Missing login details"}), 400

    email = email.strip()

    if not email:
        return jsonify({"error": "Missing login details"}), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT student_id, student_name,
                       password_hash, 'student' AS role
                FROM students
                WHERE email = %s

                UNION ALL

                SELECT instructor_id::text, instructor_name,
                       password_hash, 'instructor' AS role
                FROM instructors
                WHERE email = %s
            """, (email, email))

            users = cur.fetchall()

    if len(users) != 1:
        return jsonify({"error": "Invalid credentials"}), 401

    user = users[0]

    if not user[2]:
        return jsonify({"error": "Invalid credentials"}), 401

    if not check_password_hash(user[2], password):
        return jsonify({"error": "Invalid credentials"}), 401

    role = user[3]

    session.clear()

    session["user_id"] = (
        int(user[0]) if role == "instructor" else user[0]
    )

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
@app.route("/profile", methods=["GET"])
def get_profile():
    if "user_id" not in session:
        return jsonify({"error": "Login required"}), 401

    response = jsonify({
        "username": session["username"],
        "role": session["role"]
    })

    response.headers["Cache-Control"] = "no-store"
    return response, 200

@app.route("/instructor/exams")
@role_required("instructor")
def instructor_exams():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT exam_id, title, status, duration_minutes,
                       required_questions,
                       (SELECT COUNT(*) FROM questions q
                        WHERE q.exam_id = exams.exam_id)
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
            "duration_minutes": e[3],
            "required_questions": e[4],
            "question_count": e[5]
        }
        for e in exams
    ])

@app.route("/instructor/exams/<int:exam_id>", methods=["GET"])
@role_required("instructor")
def instructor_exam_details(exam_id):

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT e.exam_id,
                       e.title,
                       e.description,
                       e.duration_minutes,
                       e.status,
                       e.is_published,
                       (SELECT COUNT(*)
                        FROM questions q
                        WHERE q.exam_id = e.exam_id),
                       e.required_questions
                FROM exams e
                WHERE e.exam_id = %s
                AND e.instructor_id = %s
            """, (exam_id, session["user_id"]))

            exam = cur.fetchone()

    if not exam:
        return jsonify({"error": "Exam not found"}), 404

    return jsonify({
        "exam_id": exam[0],
        "title": exam[1],
        "description": exam[2],
        "duration_minutes": exam[3],
        "status": exam[4],
        "is_published": exam[5],
        "question_count": exam[6],
        "required_questions": exam[7],
        "completed_questions": exam[6],
        "remaining_questions": (
            max(0, exam[7] - exam[6])
            if exam[7] is not None else None
        ),
        "progress_percentage": (
            min(100, round(exam[6] / exam[7] * 100, 2))
            if exam[7] else None
        )
    }), 200

@app.route("/instructor/exams/<int:exam_id>/questions",
           methods=["GET"])
@role_required("instructor")
def instructor_exam_questions(exam_id):

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT status
                FROM exams
                WHERE exam_id = %s
                AND instructor_id = %s
            """, (exam_id, session["user_id"]))

            exam = cur.fetchone()

            if not exam:
                return jsonify({
                    "error": "Exam not found"
                }), 404

            cur.execute("""
                SELECT question_id,
                       question_text,
                       option_a,
                       option_b,
                       option_c,
                       option_d,
                       correct_answer,
                       topic,
                       difficulty,
                       explanation
                FROM questions
                WHERE exam_id = %s
                ORDER BY question_id
            """, (exam_id,))

            questions = cur.fetchall()

    return jsonify([
        {
            "question_id": q[0],
            "question_text": q[1],
            "option_a": q[2],
            "option_b": q[3],
            "option_c": q[4],
            "option_d": q[5],
            "correct_answer": q[6],
            "topic": q[7],
            "difficulty": q[8],
            "explanation": q[9]
        }
        for q in questions
    ]), 200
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
            "submitted_at": r[4].isoformat() if r[4] else None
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
    required_questions = data.get("required_questions")

    if type(required_questions) is not int or not 1 <= required_questions <= 200:
        return jsonify({"error": "Question count must be between 1 and 200"}), 400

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
                     duration_minutes, required_questions, status, is_published)
                    VALUES (%s, %s, %s, %s, %s, 'draft', FALSE)
                    RETURNING exam_id
                """, (
                    title,
                    description,
                    session["user_id"],
                    duration,
                    required_questions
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
        "required_questions": required_questions,
        "question_count": 0,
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
                    SELECT status, required_questions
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
                    SELECT COUNT(*) FROM questions
                    WHERE exam_id = %s
                """, (exam_id,))

                question_count = cur.fetchone()[0]

                if exam[1] is not None and question_count >= exam[1]:
                    return jsonify({
                        "error": "Required question count already reached"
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
        "exam_id": exam_id,
        "question_count": question_count + 1,
        "required_questions": exam[1]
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
                SELECT status, duration_minutes, required_questions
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

            if exam[2] is not None and question_count != exam[2]:
                return jsonify({
                    "error": "Required question count is not completed",
                    "required_questions": exam[2],
                    "question_count": question_count
                }), 409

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
            "submitted_at": r[5].isoformat() if r[5] else None
        }
        for r in results
    ]), 200
# Stage 4 - Student examination functionality

@app.route("/student/exams", methods=["GET"])
@role_required("student")
def student_exams():

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT e.exam_id,
                       e.title,
                       e.description,
                       e.duration_minutes,
                       i.instructor_name
                FROM exams e
                JOIN instructors i
                    ON e.instructor_id = i.instructor_id
                WHERE e.status = 'published'
                AND e.is_published = TRUE
                AND NOT EXISTS (
                    SELECT 1
                    FROM submissions s
                    WHERE s.exam_id = e.exam_id
                    AND s.student_id = %s
                )
                ORDER BY e.exam_id
            """, (session["user_id"],))

            exams = cur.fetchall()

    return jsonify([
        {
            "exam_id": e[0],
            "title": e[1],
            "description": e[2],
            "duration_minutes": e[3],
            "instructor_name": e[4]
        }
        for e in exams
    ]), 200
@app.route("/student/exams/<int:exam_id>/start",
           methods=["POST"])
@role_required("student")
def start_exam(exam_id):

    student_id = session["user_id"]

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT duration_minutes
                FROM exams
                WHERE exam_id = %s
                AND status = 'published'
                AND is_published = TRUE
                FOR UPDATE
            """, (exam_id,))

            exam = cur.fetchone()

            if not exam:
                return jsonify({
                    "error": "Exam is not available"
                }), 404

            cur.execute("""
                SELECT 1 FROM submissions
                WHERE student_id = %s
                AND exam_id = %s
            """, (student_id, exam_id))

            if cur.fetchone():
                return jsonify({
                    "error": "Exam already submitted"
                }), 409

            cur.execute("""
                SELECT attempt_id, started_at,
                       expires_at, status,
                       expires_at <= clock_timestamp()
                FROM exam_attempts
                WHERE student_id = %s
                AND exam_id = %s
                FOR UPDATE
            """, (student_id, exam_id))

            attempt = cur.fetchone()

            if attempt:

                if attempt[3] != "in_progress":
                    return jsonify({
                        "error": "Attempt already ended"
                    }), 409

                if attempt[4]:
                    cur.execute("""
                        UPDATE exam_attempts
                        SET status = 'expired'
                        WHERE attempt_id = %s
                    """, (attempt[0],))

                    return jsonify({
                        "error": "Exam time expired"
                    }), 409

                return jsonify({
                    "message": "Resume existing attempt",
                    "attempt_id": attempt[0],
                    "started_at": attempt[1].isoformat(),
                    "expires_at": attempt[2].isoformat()
                }), 200

            cur.execute("""
                INSERT INTO exam_attempts
                (student_id, exam_id, started_at,
                 expires_at, status)
                VALUES (
                    %s, %s,
                    statement_timestamp(),
                    statement_timestamp()
                    + (%s * INTERVAL '1 minute'),
                    'in_progress'
                )
                RETURNING attempt_id,
                          started_at, expires_at
            """, (student_id, exam_id, exam[0]))

            attempt = cur.fetchone()

    return jsonify({
        "message": "Exam started successfully",
        "attempt_id": attempt[0],
        "started_at": attempt[1].isoformat(),
        "expires_at": attempt[2].isoformat()
    }), 201
@app.route("/student/exams/<int:exam_id>/questions",
           methods=["GET"])
@role_required("student")
def student_exam_questions(exam_id):

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT a.attempt_id,
                       a.expires_at,
                       a.status,
                       a.expires_at <= clock_timestamp()
                FROM exam_attempts a
                JOIN exams e ON a.exam_id = e.exam_id
                WHERE a.student_id = %s
                AND a.exam_id = %s
                AND e.status = 'published'
                AND e.is_published = TRUE
                FOR UPDATE OF a
            """, (session["user_id"], exam_id))

            attempt = cur.fetchone()

            if not attempt:
                return jsonify({
                    "error": "Start an available exam first"
                }), 403

            if attempt[2] != "in_progress":
                return jsonify({
                    "error": "Attempt is not active"
                }), 409

            if attempt[3]:
                cur.execute("""
                    UPDATE exam_attempts
                    SET status = 'expired'
                    WHERE attempt_id = %s
                """, (attempt[0],))

                return jsonify({
                    "error": "Exam time expired"
                }), 409

            cur.execute("""
                SELECT question_id,
                       question_text,
                       option_a,
                       option_b,
                       option_c,
                       option_d
                FROM questions
                WHERE exam_id = %s
                ORDER BY question_id
            """, (exam_id,))

            questions = cur.fetchall()

    return jsonify({
        "exam_id": exam_id,
        "attempt_id": attempt[0],
        "expires_at": attempt[1].isoformat(),
        "questions": [
            {
                "question_id": q[0],
                "question_text": q[1],
                "option_a": q[2],
                "option_b": q[3],
                "option_c": q[4],
                "option_d": q[5]
            }
            for q in questions
        ]
    }), 200
@app.route("/student/exams/<int:exam_id>/submit",
           methods=["POST"])
@role_required("student")
def submit_exam(exam_id):

    student_id = session["user_id"]
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    answers = data.get("answers")

    if not isinstance(answers, dict):
        return jsonify({"error": "Invalid answers"}), 400

    submitted_answers = {}

    for question_id, answer in answers.items():

        if not question_id.isdigit():
            return jsonify({
                "error": "Invalid question ID"
            }), 400

        if not isinstance(answer, str):
            return jsonify({
                "error": "Invalid answer"
            }), 400

        answer = answer.strip().upper()

        if answer not in ("A", "B", "C", "D"):
            return jsonify({
                "error": "Invalid answer option"
            }), 400

        qid = int(question_id)

        if qid in submitted_answers:
            return jsonify({
                "error": "Duplicate question ID"
            }), 400

        submitted_answers[qid] = answer

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                # Lock exam before locking attempt
                cur.execute("""
                    SELECT status, is_published
                    FROM exams
                    WHERE exam_id = %s
                    FOR UPDATE
                """, (exam_id,))

                exam = cur.fetchone()

                if not exam:
                    return jsonify({
                        "error": "Exam not found"
                    }), 404

                # Check examination attempt
                cur.execute("""
                    SELECT attempt_id, status,
                           expires_at <= clock_timestamp()
                    FROM exam_attempts
                    WHERE student_id = %s
                    AND exam_id = %s
                    FOR UPDATE
                """, (student_id, exam_id))

                attempt = cur.fetchone()

                if not attempt:
                    return jsonify({
                        "error": "Start the exam first"
                    }), 403

                attempt_id = attempt[0]

                if attempt[1] != "in_progress":
                    return jsonify({
                        "error": "Attempt already ended"
                    }), 409

                if attempt[2]:
                    cur.execute("""
                        UPDATE exam_attempts
                        SET status = 'expired'
                        WHERE attempt_id = %s
                    """, (attempt_id,))

                    return jsonify({
                        "error": "Exam time expired"
                    }), 409

                if exam[0] != "published" or not exam[1]:
                    return jsonify({
                        "error": "Exam is closed"
                    }), 409

                # Prevent duplicate submissions
                cur.execute("""
                    SELECT 1
                    FROM submissions
                    WHERE student_id = %s
                    AND exam_id = %s
                """, (student_id, exam_id))

                if cur.fetchone():
                    return jsonify({
                        "error": "Exam already submitted"
                    }), 409

                # Retrieve correct answers internally
                cur.execute("""
                    SELECT question_id, correct_answer
                    FROM questions
                    WHERE exam_id = %s
                """, (exam_id,))

                correct_answers = dict(cur.fetchall())

                total_questions = len(correct_answers)

                if total_questions == 0:
                    return jsonify({
                        "error": "Exam has no questions"
                    }), 409

                # Validate question ownership
                if not set(submitted_answers).issubset(
                    correct_answers
                ):
                    return jsonify({
                        "error": "Invalid exam questions"
                    }), 400

                # Automatic grading
                score = sum(
                    submitted_answers.get(qid) == correct
                    for qid, correct in correct_answers.items()
                )

                # Recheck deadline before accepting submission
                cur.execute("""
                    SELECT expires_at <= clock_timestamp()
                    FROM exam_attempts
                    WHERE attempt_id = %s
                """, (attempt_id,))

                if cur.fetchone()[0]:
                    cur.execute("""
                        UPDATE exam_attempts
                        SET status = 'expired'
                        WHERE attempt_id = %s
                    """, (attempt_id,))

                    return jsonify({
                        "error": "Exam time expired"
                    }), 409

                # Save submission
                cur.execute("""
                    INSERT INTO submissions
                    (student_id, exam_id, score,
                     total_questions, attempt_id)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING submission_id
                """, (
                    student_id,
                    exam_id,
                    score,
                    total_questions,
                    attempt_id
                ))

                submission_id = cur.fetchone()[0]

                # Save individual answers
                for question_id, answer in submitted_answers.items():

                    cur.execute("""
                        INSERT INTO answers
                        (submission_id, question_id,
                         selected_answer, exam_id)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        submission_id,
                        question_id,
                        answer,
                        exam_id
                    ))

                # Complete the attempt
                cur.execute("""
                    UPDATE exam_attempts
                    SET status = 'submitted'
                    WHERE attempt_id = %s
                """, (attempt_id,))

    except UniqueViolation:
        return jsonify({
            "error": "Duplicate submission or answer"
        }), 409

    except psycopg.Error:
        app.logger.exception("Exam submission failed")

        return jsonify({
            "error": "Unable to submit exam"
        }), 500

    return jsonify({
        "message": "Exam submitted successfully",
        "submission_id": submission_id,
        "score": score,
        "total_questions": total_questions,
        "percentage": round(
            score / total_questions * 100, 2
        )
    }), 201
@app.route("/student/history", methods=["GET"])
@role_required("student")
def student_history():

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT e.exam_id,
                       e.title,
                       a.attempt_id,
                       a.started_at,
                       a.expires_at,
                       CASE
                           WHEN a.status = 'in_progress'
                           AND a.expires_at <= clock_timestamp()
                           THEN 'expired'
                           ELSE a.status
                       END,
                       s.score,
                       s.total_questions,
                       s.submitted_at
                FROM exam_attempts a
                JOIN exams e
                    ON a.exam_id = e.exam_id
                LEFT JOIN submissions s
                    ON s.attempt_id = a.attempt_id
                WHERE a.student_id = %s
                ORDER BY a.started_at DESC
            """, (session["user_id"],))

            history = cur.fetchall()

    return jsonify([
        {
            "exam_id": h[0],
            "title": h[1],
            "attempt_id": h[2],
            "started_at": h[3].isoformat(),
            "expires_at": h[4].isoformat(),
            "status": h[5],
            "score": h[6],
            "total_questions": h[7],
            "submitted_at": (
                h[8].isoformat() if h[8] else None
            )
        }
        for h in history
    ]), 200
@app.route(
    "/instructor/exams/<int:exam_id>/submissions/<int:submission_id>",
    methods=["GET"]
)
@role_required("instructor")
def individual_submission(exam_id, submission_id):

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT s.submission_id,
                       s.student_id,
                       st.student_name,
                       e.title,
                       s.score,
                       s.total_questions,
                       s.submitted_at
                FROM submissions s
                JOIN students st
                    ON s.student_id = st.student_id
                JOIN exams e
                    ON s.exam_id = e.exam_id
                WHERE s.submission_id = %s
                AND s.exam_id = %s
                AND e.instructor_id = %s
            """, (
                submission_id,
                exam_id,
                session["user_id"]
            ))

            result = cur.fetchone()

            if not result:
                return jsonify({
                    "error": "Submission not found"
                }), 404

            cur.execute("""
                SELECT q.question_id,
                       q.question_text,
                       q.option_a,
                       q.option_b,
                       q.option_c,
                       q.option_d,
                       a.selected_answer,
                       q.correct_answer,
                       q.topic,
                       q.explanation
                FROM questions q
                LEFT JOIN answers a
                    ON q.question_id = a.question_id
                    AND a.exam_id = q.exam_id
                    AND a.submission_id = %s
                WHERE q.exam_id = %s
                ORDER BY q.question_id
            """, (submission_id, exam_id))

            answers = cur.fetchall()

    return jsonify({
        "submission_id": result[0],
        "student_id": result[1],
        "student_name": result[2],
        "exam": result[3],
        "score": result[4],
        "total_questions": result[5],
        "percentage": round(
            result[4] / result[5] * 100, 2
        ),
        "submitted_at": (
            result[6].isoformat() if result[6] else None
        ),
        "answers": [
            {
                "question_id": a[0],
                "question_text": a[1],
                "option_a": a[2],
                "option_b": a[3],
                "option_c": a[4],
                "option_d": a[5],
                "selected_answer": a[6],
                "correct_answer": a[7],
                "is_correct": (
                    a[6] is not None and a[6] == a[7]
                ),
                "topic": a[8],
                "explanation": a[9]
            }
            for a in answers
        ]
    }), 200
@app.route(
    "/instructor/exams/<int:exam_id>/analytics",
    methods=["GET"]
)
@role_required("instructor")
def exam_analytics(exam_id):

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT title
                FROM exams
                WHERE exam_id = %s
                AND instructor_id = %s
            """, (exam_id, session["user_id"]))

            exam = cur.fetchone()

            if not exam:
                return jsonify({
                    "error": "Exam not found"
                }), 404

            cur.execute("""
                SELECT COUNT(*),
                       AVG(score * 100.0 / total_questions),
                       MAX(score * 100.0 / total_questions),
                       MIN(score * 100.0 / total_questions),
                       COUNT(*) FILTER (
                           WHERE score * 100.0 /
                           total_questions >= 50
                       ),
                       COUNT(*) FILTER (
                           WHERE score * 100.0 /
                           total_questions < 50
                       )
                FROM submissions
                WHERE exam_id = %s
            """, (exam_id,))

            stats = cur.fetchone()

    total = stats[0]
    passed = stats[4]
    failed = stats[5]

    return jsonify({
        "exam_id": exam_id,
        "exam_title": exam[0],
        "total_submissions": total,
        "average_grade": (
            round(float(stats[1]), 2) if total else None
        ),
        "highest_grade": (
            round(float(stats[2]), 2) if total else None
        ),
        "lowest_grade": (
            round(float(stats[3]), 2) if total else None
        ),
        "passing_grade": 50,
        "passed_students": passed,
        "failed_students": failed,
        "pass_rate": (
            round(passed / total * 100, 2)
            if total else None
        )
    }), 200
@app.route(
    "/instructor/exams/<int:exam_id>/performance",
    methods=["GET"]
)
@role_required("instructor")
def exam_performance(exam_id):

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT title
                FROM exams
                WHERE exam_id = %s
                AND instructor_id = %s
            """, (exam_id, session["user_id"]))

            exam = cur.fetchone()

            if not exam:
                return jsonify({
                    "error": "Exam not found"
                }), 404

            cur.execute("""
                SELECT q.question_id,
                       q.question_text,
                       q.topic,
                       q.difficulty,
                       COUNT(a.answer_id),
                       COUNT(a.answer_id) FILTER (
                           WHERE a.selected_answer =
                                 q.correct_answer
                       )
                FROM questions q
                LEFT JOIN answers a
                    ON q.question_id = a.question_id
                    AND q.exam_id = a.exam_id
                WHERE q.exam_id = %s
                GROUP BY q.question_id,
                         q.question_text,
                         q.topic,
                         q.difficulty
                ORDER BY q.question_id
            """, (exam_id,))

            rows = cur.fetchall()

    questions = []
    topics = {}

    for row in rows:

        total = row[4]
        correct = row[5]
        incorrect = total - correct
        topic = row[2] or "Uncategorized"

        questions.append({
            "question_id": row[0],
            "question_text": row[1],
            "topic": topic,
            "difficulty": row[3],
            "total_answers": total,
            "correct_answers": correct,
            "incorrect_answers": incorrect,
            "accuracy": (
                round(correct / total * 100, 2)
                if total else None
            )
        })

        if topic not in topics:
            topics[topic] = {
                "total_answers": 0,
                "correct_answers": 0,
                "question_count": 0
            }

        topics[topic]["total_answers"] += total
        topics[topic]["correct_answers"] += correct
        topics[topic]["question_count"] += 1

    topic_performance = []

    for topic, stats in topics.items():

        total = stats["total_answers"]
        correct = stats["correct_answers"]

        topic_performance.append({
            "topic": topic,
            "question_count": stats["question_count"],
            "total_answers": total,
            "correct_answers": correct,
            "incorrect_answers": total - correct,
            "accuracy": (
                round(correct / total * 100, 2)
                if total else None
            )
        })

    return jsonify({
        "exam_id": exam_id,
        "exam_title": exam[0],
        "question_performance": questions,
        "topic_performance": topic_performance
    }), 200
@app.route(
    "/instructor/exams/<int:exam_id>/export",
    methods=["GET"]
)
@role_required("instructor")
def export_grades(exam_id):

    import csv
    import io
    from flask import Response

    with get_db_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT title
                FROM exams
                WHERE exam_id = %s
                AND instructor_id = %s
            """, (exam_id, session["user_id"]))

            exam = cur.fetchone()

            if not exam:
                return jsonify({
                    "error": "Exam not found"
                }), 404

            cur.execute("""
                SELECT s.student_id,
                       st.student_name,
                       s.score,
                       s.total_questions,
                       s.submitted_at
                FROM submissions s
                JOIN students st
                    ON s.student_id = st.student_id
                WHERE s.exam_id = %s
                ORDER BY s.student_id
            """, (exam_id,))

            results = cur.fetchall()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Student ID",
        "Student Name",
        "Score",
        "Total Questions",
        "Percentage",
        "Result",
        "Submitted At"
    ])

    def safe_cell(value):
        value = str(value)
        if value.lstrip().startswith(
            ("=", "+", "-", "@")
        ) or value.startswith(("\t", "\r", "\n")):
            return "'" + value
        return value

    for row in results:

        percentage = round(
            row[2] / row[3] * 100, 2
        )

        writer.writerow([
            safe_cell(row[0]),
            safe_cell(row[1]),
            row[2],
            row[3],
            percentage,
            "Pass" if percentage >= 50 else "Fail",
            row[4].isoformat() if row[4] else ""
        ])

    return Response(
        "\ufeff" + output.getvalue(),
        content_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition":
                f"attachment; filename=exam_{exam_id}_grades.csv",
            "Cache-Control": "no-store"
        }
    )



# ========================================
# ExamRush Frontend Rendering Routes
# ========================================

@app.route("/portal/login")
def portal_login():

    if "user_id" in session:

        if session.get("role") == "instructor":
            return redirect(url_for("portal_instructor"))

        if session.get("role") == "student":
            return redirect(url_for("portal_student"))

    return render_template("login.html")


@app.route("/portal/instructor")
def portal_instructor():

    if "user_id" not in session:
        return redirect(url_for("portal_login"))

    if session.get("role") != "instructor":
        abort(403)

    return render_template(
        "instructor/dashboard.html",
        username=session["username"],
        role=session["role"],
        page_title="Instructor Dashboard"
    )


@app.route("/portal/student")
def portal_student():

    if "user_id" not in session:
        return redirect(url_for("portal_login"))

    if session.get("role") != "student":
        abort(403)

    return render_template(
        "student/dashboard.html",
        username=session["username"],
        role=session["role"],
        page_title="Student Dashboard"
    )