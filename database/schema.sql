BEGIN;

-- 1. Students table
CREATE TABLE students (
    student_id VARCHAR(20) PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    department VARCHAR(100) NOT NULL
);

-- 2. Exams table
CREATE TABLE exams (
    exam_id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    is_published BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Questions table
CREATE TABLE questions (
    question_id SERIAL PRIMARY KEY,
    exam_id INTEGER NOT NULL REFERENCES exams(exam_id),
    question_text TEXT NOT NULL,
    option_a TEXT NOT NULL,
    option_b TEXT NOT NULL,
    option_c TEXT NOT NULL,
    option_d TEXT NOT NULL,
    correct_answer CHAR(1) NOT NULL
        CHECK (correct_answer IN ('A', 'B', 'C', 'D'))
);

-- 4. Submissions table
CREATE TABLE submissions (
    submission_id SERIAL PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL REFERENCES students(student_id),
    exam_id INTEGER NOT NULL REFERENCES exams(exam_id),
    score INTEGER NOT NULL CHECK (score >= 0),
    total_questions INTEGER NOT NULL CHECK (total_questions > 0),
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CHECK (score <= total_questions),
    UNIQUE (student_id, exam_id)
);

-- 5. Answers table
CREATE TABLE answers (
    answer_id SERIAL PRIMARY KEY,
    submission_id INTEGER NOT NULL REFERENCES submissions(submission_id),
    question_id INTEGER NOT NULL REFERENCES questions(question_id),
    selected_answer CHAR(1) NOT NULL
        CHECK (selected_answer IN ('A', 'B', 'C', 'D')),
    UNIQUE (submission_id, question_id)
);

COMMIT;
