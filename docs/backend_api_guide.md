# ExamRush — Backend API & Frontend Integration Guide

Backend branch: `feature/backend-exams` | PR #17 (depends on PR #12)

## 1. Connection and authentication

Use the deployed backend origin. Local secure-backend test address: `http://127.0.0.1:8086` (on the backend VM only). Prefer serving the frontend and API from the same origin. Cross-origin CORS support is not implemented in the reviewed code; coordinate a reverse proxy if needed.

Authentication uses Flask session cookies, not JWT. Cookies are HttpOnly, SameSite=Lax and Secure by default. Use HTTPS in deployment; COOKIE_SECURE=false is for local HTTP testing only. Keep SECRET_KEY consistent across replicas and never expose it or database credentials to the frontend.

All POST, PUT and DELETE requests require a CSRF token, including login and logout. GET /csrf-token returns `{ "csrf_token": "..." }` with Cache-Control: no-store. Fetch a new token after login and logout because the session is cleared. Send cookies with requests. Do not store passwords or tokens in persistent browser storage.

### JavaScript integration (same origin)

```js
let csrfToken;
async function refreshCsrf() {
  const res = await fetch('/csrf-token', { credentials: 'same-origin', cache: 'no-store' });
  if (!res.ok) throw new Error('Unable to obtain CSRF token');
  csrfToken = (await res.json()).csrf_token;
}
async function api(path, method = 'GET', body) {
  const headers = {};
  if (['POST', 'PUT', 'DELETE'].includes(method)) {
    if (!csrfToken) await refreshCsrf();
    headers['X-CSRFToken'] = csrfToken;
  }
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  const res = await fetch(path, {
    method, headers, credentials: 'same-origin',
    ...(body !== undefined ? { body: JSON.stringify(body) } : {})
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const error = new Error(data.error || `HTTP ${res.status}`);
    error.status = res.status;
    error.details = data;
    throw error;
  }
  return data;
}
async function login(email, password, role) {
  await refreshCsrf();
  const user = await api('/login', 'POST', { email, password, role });
  csrfToken = undefined;
  await refreshCsrf();
  return user;
}
async function logout() {
  await api('/logout', 'POST');
  csrfToken = undefined;
  await refreshCsrf();
}
```

On CSRF failure, refresh the token and let the user retry the action; do not blindly retry submissions. On 401, prompt for login. The backend enforces roles and ownership regardless of frontend controls.

## 2. System and authentication endpoints

| Method | Path | Request | Success response |
|---|---|---|---|
| GET | `/` | None | 200: application, status, database, students, exams, questions |
| GET | `/csrf-token` | None | 200: csrf_token |
| POST | `/login` | email, password, role | 200: message, username, role |
| POST | `/logout` | None | 200: message |

Login accepts JSON or form data; role must be `student` or `instructor`. All three fields must be nonempty strings. Invalid credentials return 401; missing details or invalid role return 400. Login does not return user_id or an access token.

## 3. Instructor endpoints

All require an instructor session. Exam-specific operations are restricted to the owner. In paths below, replace `{exam_id}`, `{question_id}` and `{submission_id}` with actual integer IDs.

| Method | Path | Body | Success |
|---|---|---|---|
| GET | `/instructor/exams` | None | 200 array: exam_id, title, status, duration_minutes |
| GET | `/instructor/results` | None | 200 array: submission_id, student_id, exam, score, total_questions |
| POST | `/instructor/exams` | Exam JSON | 201: message, exam_id, title, duration_minutes, status |
| POST | `/instructor/exams/{exam_id}/questions` | Question JSON | 201: message, question_id, exam_id |
| PUT | `/instructor/exams/{exam_id}/questions/{question_id}` | Full question JSON | 200: message, question_id, exam_id |
| DELETE | `/instructor/exams/{exam_id}/questions/{question_id}` | None | 200: message, question_id, exam_id |
| POST | `/instructor/exams/{exam_id}/publish` | None | 200: message, exam_id, status, question_count |
| POST | `/instructor/exams/{exam_id}/close` | None | 200: message, exam_id, status |
| GET | `/instructor/exams/{exam_id}/submissions` | None | 200 array: submission_id, student_id, student_name, score, total_questions, percentage, submitted_at |
| GET | `/instructor/exams/{exam_id}/submissions/{submission_id}` | None | 200: individual submission (section 5) |
| GET | `/instructor/exams/{exam_id}/analytics` | None | 200: analytics (section 5) |
| GET | `/instructor/exams/{exam_id}/performance` | None | 200: performance (section 5) |
| GET | `/instructor/exams/{exam_id}/export` | None | 200 CSV file |

### Create exam

```json
{"title":"Cloud Practice Exam","description":"Practice MCQs","duration_minutes":30}
```

Title: nonempty string, max 200 characters; description optional string (default empty); duration positive integer. Duplicate title: 409. New exams are draft.

### Add or edit question

```json
{
  "question_text":"What is Docker?",
  "option_a":"Container platform",
  "option_b":"Database",
  "option_c":"Text editor",
  "option_d":"Browser",
  "correct_answer":"A",
  "topic":"Docker",
  "difficulty":"easy",
  "explanation":"Docker runs applications in containers."
}
```

First six fields are required nonempty strings. Correct answer is normalized to uppercase A/B/C/D. Optional topic: string up to 100 characters; difficulty: easy, medium, hard or null; explanation: string or null. PUT replaces all question fields; omitted optional fields become null. Duplicate question: 409.

Lifecycle: draft → published → closed. Questions can only be added, edited or deleted in draft with no student attempts/submissions. Publishing requires positive duration and at least one question. Closing requires published status. Invalid transitions or existing student activity return 409; missing or unowned exams/questions return 404. No request body is needed for publish, close or delete.

## 4. Student endpoints

All require a student session. Identity comes from the session, not a supplied student ID.

| Method | Path | Body | Success |
|---|---|---|---|
| GET | `/student/exams` | None | 200 array: exam_id, title, description, duration_minutes, instructor_name |
| POST | `/student/exams/{exam_id}/start` | None | 201 new attempt or 200 resumed: message, attempt_id, started_at, expires_at |
| GET | `/student/exams/{exam_id}/questions` | None | 200: exam_id, attempt_id, expires_at, questions |
| POST | `/student/exams/{exam_id}/submit` | Answers JSON | 201: message, submission_id, score, total_questions, percentage |
| GET | `/student/results` | None | 200 array: submission_id, exam, score, total_questions, submitted_at |
| GET | `/student/history` | None | 200 array: exam_id, title, attempt_id, started_at, expires_at, status, score, total_questions, submitted_at |

Available exams are published and not already submitted by the student. Starting again resumes an active, unexpired attempt without resetting its deadline. Questions require an active attempt and published exam. Each question contains question_id, question_text, option_a, option_b, option_c, option_d; correct answers are not exposed.

```js
const exams = await api('/student/exams');
// examId is selected by the student
const attempt = await api(`/student/exams/${examId}/start`, 'POST');
const exam = await api(`/student/exams/${examId}/questions`);
const remainingMs = Math.max(0, Date.parse(exam.expires_at) - Date.now());
```

Use expires_at for the countdown, not a fresh duration after refresh. The server enforces the deadline. Submit before expiry; a request arriving late can be rejected. The frontend must manage unsent selections; there is no answer autosave API.

### Submit answers

```json
{"answers":{"51":"A","52":"C"}}
```

Use actual question IDs as object keys, not question positions. Values must be A/B/C/D (normalized by backend). Unanswered questions may be omitted and count as incorrect; an empty answers object is accepted. Invalid IDs, options or questions from another exam return 400. No attempt_id or score is needed in the request. The backend grades and stores the submission. Prevent repeated clicks; duplicate, expired, closed or ended attempts return 409. Starting an unavailable exam returns 404; accessing questions or submitting without the required attempt returns 403. History statuses include in_progress, submitted and expired; grades and submitted_at may be null for incomplete attempts.

## 5. Instructor reporting response fields

### Individual submission

Object: submission_id, student_id, student_name, exam, score, total_questions, percentage, submitted_at, answers (array).

Each answer: question_id, question_text, option_a, option_b, option_c, option_d, selected_answer, correct_answer, is_correct, topic, explanation. Unanswered questions have selected_answer=null and is_correct=false. Only the owning instructor can access the record.

### Analytics

Object: exam_id, exam_title, total_submissions, average_grade, highest_grade, lowest_grade, passing_grade, passed_students, failed_students, pass_rate. Grades and pass_rate are percentages. Passing threshold is 50. With no submissions, counts are zero and average/highest/lowest/pass_rate are null.

### Performance

Object: exam_id, exam_title, question_performance (array), topic_performance (array).

Question item: question_id, question_text, topic, difficulty, total_answers, correct_answers, incorrect_answers, accuracy.

Topic item: topic, question_count, total_answers, correct_answers, incorrect_answers, accuracy.

Accuracy is a percentage of recorded answers, not all submissions. Unanswered questions are excluded from these answer counts. Accuracy is null if no answers exist. Missing/empty topic is reported as Uncategorized.

### CSV export

Use a normal same-origin download link after instructor login:

```js
window.location.href = `/instructor/exams/${examId}/export`;
```

Response: text/csv; charset=utf-8, attachment filename `exam_{exam_id}_grades.csv`, Cache-Control: no-store. Columns: Student ID, Student Name, Score, Total Questions, Percentage, Result, Submitted At. CSV result uses the rounded percentage with threshold 50; analytics uses the unrounded percentage. Do not parse the CSV as JSON.

## 6. Error handling

| HTTP status | Meaning |
|---|---|
| 200 | Successful read/update/action or resumed attempt |
| 201 | Resource created, new attempt or submission |
| 400 | Invalid input or CSRF failure |
| 401 | Login required or invalid credentials |
| 403 | Wrong role or required attempt missing |
| 404 | Missing, unavailable or unowned resource |
| 409 | Duplicate or invalid state, expired/ended attempt |
| 500 | Server error; submission handler returns Unable to submit exam on database errors |

Handled errors generally return `{ "error": "..." }`. CSRF errors also include `reason`. Unexpected server errors may not return JSON. CSRF validation can reject a mutation before the role check. Timestamp formats vary: explicit isoformat fields use ISO strings; other datetime fields are serialized by Flask. Handle nulls and parse dates accordingly.

## 7. Integration notes and known gaps

- 26 method/path combinations are implemented in the reviewed backend.
- Instructor exam details, existing questions and current-session profile endpoints are now implemented.
- Exam metadata update/delete, registration, answer autosave and student answer-review endpoints are not currently implemented.
- GET /student/exams can include exams with expired attempts but no submission; handle the start endpoint's 409 response.
- Coordinate final frontend routes, same-origin deployment, environment configuration and shared testing with the team. Examples use illustrative IDs and are not additional test results.
- Backend environment variables: SECRET_KEY and DB_PASSWORD required; DB_HOST defaults to examrush-db, DB_PORT to 5432, DB_NAME to examrush_db, DB_USER to examrush_user, COOKIE_SECURE to true. These are backend-only settings, not frontend configuration.
- Local backend verification does not establish production or frontend integration readiness.

## Additional Frontend Endpoints

Added on December 13, 2026.

### GET /profile

Returns the currently authenticated user's profile.

Access: Authenticated students and instructors.

Response (200):
```json
{
  "username": "Test Instructor",
  "role": "instructor"
}
```

Returns 401 if the user is not authenticated.
Use this endpoint after refreshing the website.

### GET /instructor/exams/{exam_id}

Returns full exam details.

Access: Exam owner only.

Response (200):
```json
{
  "exam_id": 1,
  "title": "Cloud Computing",
  "description": "Fundamentals of cloud computing and virtualization",
  "duration_minutes": 30,
  "status": "draft",
  "is_published": false,
  "question_count": 10
}
```

### GET /instructor/exams/{exam_id}/questions

Returns existing exam questions for instructor management.

Access: Exam owner only.

Response (200):
```json
[
  {
    "question_id": 10,
    "question_text": "What is the purpose of persistent storage?",
    "option_a": "Increase CPU speed",
    "option_b": "Retain data after service restarts",
    "option_c": "Delete temporary files",
    "option_d": "Reduce network traffic",
    "correct_answer": "B",
    "topic": null,
    "difficulty": null,
    "explanation": null
  }
]
```

Returns an empty array if the exam has no questions.

Questions can be retrieved in any exam status.
Editing and deletion remain restricted to eligible draft exams.

### Security and Integration Notes

- All three endpoints use GET.
- No CSRF token is required for these GET requests.
- Include the authenticated session cookie.
- 401: User is not authenticated.
- 403: Incorrect user role for instructor endpoints.
- 404: Exam does not exist or belongs to another instructor.
- Optional question fields may be null.

All three endpoints passed local functional and access-control testing.

## Exam Creation Workflow

### Create Exam

POST /instructor/exams

The request must include required_questions as a positive integer.

Example:
{
    "title": "Cloud Computing Exam",
    "description": "Practice exam",
    "duration_minutes": 30,
    "required_questions": 5
}

### Progress and Resume

GET /instructor/exams

Returns required_questions and question_count for each exam.

GET /instructor/exams/<exam_id>

Returns:
- required_questions
- question_count
- completed_questions
- remaining_questions
- progress_percentage
- status

GET /instructor/exams/<exam_id>/questions

Returns saved questions ordered by question_id.

Saved questions persist in the database. Existing draft exams
can be resumed using the exam ID and saved question count.

Existing PUT and DELETE question endpoints remain supported.

### Validation

- Invalid required question count: HTTP 400.
- Adding questions beyond the required count: HTTP 409.
- Publishing an incomplete exam: HTTP 409.
- Publishing a completed exam: HTTP 200.
- Unauthorized access and ownership restrictions remain enforced.

### Database Migration

Apply database/migrations/003_exam_question_count.sql
before deploying the updated backend to an existing database.

The schema and runtime permission files have also been updated.

Existing exams retain NULL required_questions and their
previous publishing rules.

### Local Verification - 2026-12-15

All workflow tests passed using Flask test_client,
test sessions, PostgreSQL and the restricted runtime role.

Verified creation, saved progress, resume, question editing,
deletion, question limits, publishing validation, CSRF,
role restrictions and instructor ownership.

Frontend integration and shared deployment verification
remain pending team coordination.
