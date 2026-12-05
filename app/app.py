from flask import Flask, jsonify
import psycopg
import os

app = Flask(__name__)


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
