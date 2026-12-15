# ExamRush — Frontend Documentation

Developer: Khadija Ghanem
Course: CET322 — Cloud Computing
Last updated: December 13, 2026

## 1. Overview

ExamRush is a university examination and results platform
that allows instructors to create and manage examinations,
monitor student performance and analyze examination results.

Students can access published examinations, answer questions,
submit their answers and view their automatically graded results.

The frontend development was divided into two stages:

- Initial frontend foundation and responsive interface design.
- Frontend-backend integration using REST API endpoints.

The frontend communicates with the Flask backend, which
handles authentication, database operations, examination
management and automatic grading.

## 2. Technologies

- HTML5: Page structure and forms.
- CSS3: Styling and responsive layouts.
- JavaScript: Dynamic interfaces, event handling and API requests.
- Jinja2: Reusable templates and server-side rendering.
- Flask: Backend API and frontend rendering routes.
- Flask-WTF: CSRF protection.
- Gunicorn: Application server.
- PostgreSQL: Database management through the backend.
- Psycopg: Backend PostgreSQL connectivity.
- Node.js: JavaScript syntax verification.
- Git and GitHub: Version control and team collaboration.
- VS Code: Development environment.
- Ubuntu and VMware Workstation: Virtual development environment.

## 3. Frontend File Structure

```text
app/
├── app.py
├── Dockerfile
├── requirements.txt
├── static/
│   ├── css/
│   │   └── style.css
│   ├── images/
│   └── js/
│       ├── main.js
│       ├── student.js
│       └── instructor-reports.js
└── templates/
    ├── base.html
    ├── dashboard_layout.html
    ├── login.html
    ├── components/
    │   ├── navbar.html
    │   └── sidebar.html
    ├── instructor/
    │   └── dashboard.html
    └── student/
        └── dashboard.html
```

## 4. Frontend Architecture

The frontend uses reusable Jinja2 templates to maintain
consistent layouts across the application.

- base.html: Shared HTML foundation and static resources.
- dashboard_layout.html: Shared dashboard structure.
- navbar.html: Page title and user information.
- sidebar.html: Role-based navigation and logout.
- style.css: Shared styling and responsive layouts.
- main.js: Authentication, API communication and instructor
  examination management.
- student.js: Student dashboard and examination workflow.
- instructor-reports.js: Grades, analytics and reporting.

JavaScript communicates with the backend using the Fetch API.
JSON responses are used to update the interface dynamically.

The frontend does not connect directly to PostgreSQL.
Database operations are performed through the backend.

## 5. Frontend Rendering Routes

| Route | Purpose |
| --- | --- |
| /portal/login | Login page |
| /portal/instructor | Instructor dashboard |
| /portal/student | Student dashboard |

The instructor and student portal routes require an
authenticated session and the appropriate user role.

Unauthenticated users are redirected to the login page.
Users attempting to access the wrong portal receive HTTP 403.

Frontend rendering routes are separated from backend API
routes to avoid route conflicts.

## 6. Authentication and Security Integration

Authentication uses Flask session cookies rather than JWT.

The frontend implements:

- Email and password authentication.
- Student and instructor role selection.
- Login form validation.
- Role-based redirection.
- Logout functionality.
- Session cookie handling.
- CSRF token retrieval and refresh.
- Error handling for unsuccessful authentication.
- Redirection when an authenticated session is no longer valid.

### Authentication API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | /csrf-token | Retrieve CSRF token |
| POST | /login | Authenticate user |
| POST | /logout | End user session |
| GET | /profile | Retrieve current user profile |

### CSRF Protection

The frontend retrieves a CSRF token before sending
state-changing requests.

The token is included in the X-CSRFToken request header.

A new token is retrieved after login and logout because
the backend clears the previous session.

Requests preserve same-origin session cookies.

Passwords and CSRF tokens are not stored in persistent
browser storage.

Database credentials and the Flask SECRET_KEY remain
backend-only configuration values.

Production deployment requires HTTPS and secure cookies.

## 7. Instructor Portal

### 7.1 Dashboard

The instructor dashboard retrieves backend data to display:

- Total examinations.
- Published examinations.
- Number of unique students with submissions.
- Total submissions.
- Recent examinations.
- Examination durations and statuses.

### 7.2 Examination Management

The instructor interface implements:

- Creating examinations.
- Viewing examination details.
- Viewing existing questions.
- Adding questions.
- Editing questions.
- Deleting questions.
- Publishing examinations.
- Closing examinations.

Question management follows the backend examination
lifecycle:

Draft -> Published -> Closed

The backend validates ownership, examination status
and allowed operations.

### 7.3 Question Management

The question form supports:

- Question text.
- Four multiple-choice options.
- Correct answer.
- Topic.
- Difficulty.
- Answer explanation.

Required fields are validated before submission.
Backend validation remains authoritative.

### 7.4 Instructor API Endpoints

| Method | Endpoint |
| --- | --- |
| GET | /instructor/exams |
| GET | /instructor/results |
| POST | /instructor/exams |
| GET | /instructor/exams/{exam_id} |
| GET | /instructor/exams/{exam_id}/questions |
| POST | /instructor/exams/{exam_id}/questions |
| PUT | /instructor/exams/{exam_id}/questions/{question_id} |
| DELETE | /instructor/exams/{exam_id}/questions/{question_id} |
| POST | /instructor/exams/{exam_id}/publish |
| POST | /instructor/exams/{exam_id}/close |

## 8. Student Portal

### 8.1 Student Dashboard

The student dashboard implements:

- Available examinations.
- Completed examinations.
- Average examination score.
- Passed examinations.
- Examination results.
- Examination history.

### 8.2 Examination Workflow

The student examination workflow includes:

1. Retrieve available published examinations.
2. Select an examination.
3. Start or resume an examination attempt.
4. Retrieve examination questions.
5. Display multiple-choice answer options.
6. Display the remaining examination time.
7. Submit selected answers.
8. Display the backend-generated examination result.
9. Refresh results and examination history.

### 8.3 Countdown Timer

The examination countdown uses the expiration timestamp
provided by the backend.

This prevents the frontend from starting a new full-duration
timer when an existing attempt is resumed.

The backend remains responsible for enforcing the
examination deadline.

### 8.4 Automatic Grading

The frontend sends selected answers using the actual
question IDs.

The backend performs automatic grading and stores
the examination submission.

The frontend displays the returned score, percentage
and result status.

Correct answers are not exposed through the student
question retrieval endpoint.

### 8.5 Student API Endpoints

| Method | Endpoint |
| --- | --- |
| GET | /student/exams |
| POST | /student/exams/{exam_id}/start |
| GET | /student/exams/{exam_id}/questions |
| POST | /student/exams/{exam_id}/submit |
| GET | /student/results |
| GET | /student/history |

## 9. Instructor Reporting and Analytics

The instructor reporting interface was implemented
in instructor-reports.js.

### 9.1 Student Grades

The instructor can select an examination and retrieve
its student submissions.

The reporting interface supports:

- Student identification.
- Student names.
- Examination scores.
- Total questions.
- Grade percentages.
- Submission dates.
- Individual submission details.

### 9.2 Individual Submission Details

The interface supports displaying:

- Question text.
- Available answer options.
- Student-selected answer.
- Correct answer.
- Correct or incorrect answer status.
- Answer explanations when available.

### 9.3 CSV Export

The instructor can request examination grades as a CSV
download using the backend export endpoint.

The backend generates the CSV file.
The frontend initiates the authenticated download.

### 9.4 Examination Analytics

The analytics interface supports:

- Total submissions.
- Average grade.
- Highest grade.
- Lowest grade.
- Number of passed students.
- Number of failed students.
- Pass rate.
- Passing grade.

### 9.5 Performance Analysis

The interface supports question-level and topic-level
performance reports.

These reports include:

- Total recorded answers.
- Correct answers.
- Incorrect answers.
- Accuracy percentages.
- Question topics.
- Question difficulty where available.

The frontend displays backend-generated analytics
rather than independently calculating these reports.

### 9.6 Reporting API Endpoints

| Method | Endpoint |
| --- | --- |
| GET | /instructor/exams/{exam_id}/submissions |
| GET | /instructor/exams/{exam_id}/submissions/{submission_id} |
| GET | /instructor/exams/{exam_id}/analytics |
| GET | /instructor/exams/{exam_id}/performance |
| GET | /instructor/exams/{exam_id}/export |

## 10. Sidebar Navigation

### Instructor Navigation

- Dashboard.
- Create Exam.
- Manage Exams.
- Student Grades.
- Analytics.
- Logout.

### Student Navigation

- Dashboard.
- Available Exams.
- My Results.
- Exam History.
- Logout.

Navigation links reference the corresponding dashboard
sections.

The Create Exam sidebar link uses JavaScript to trigger
the existing examination creation form.

## 11. Responsive Design

The frontend uses CSS media queries to support
different screen sizes.

Responsive design includes:

- Flexible dashboard layouts.
- Responsive statistics cards.
- Form layouts.
- Table overflow handling.
- Navigation components.
- Examination question cards.
- Reporting controls.
- Consistent buttons, colors and typography.

The initial frontend was visually tested using Firefox
inside the Ubuntu VM, including a mobile viewport
of 390 x 844 pixels.

The updated integrated interfaces still require
final responsive and browser testing.

## 12. API Error Handling

The frontend handles backend HTTP responses and
displays appropriate messages.

| HTTP Status | Meaning |
| --- | --- |
| 200 | Successful request |
| 201 | Resource created |
| 400 | Invalid input or CSRF validation failure |
| 401 | Authentication required or invalid credentials |
| 403 | Access forbidden |
| 404 | Resource unavailable or not found |
| 409 | Duplicate resource or invalid examination state |
| 500 | Internal server error |

The interface includes loading states, error messages
and controls intended to prevent repeated submissions.

## 13. Cloud Development Environment

Frontend development was performed on:

- VMware Workstation.
- Ubuntu virtual machine: Cloud-Server-02.
- Visual Studio Code.
- Python virtual environment: .examrush-venv.
- Git and GitHub.

The Python environment contains Flask, Flask-WTF,
Gunicorn and Psycopg.

The frontend is served through the Flask application
and can be packaged with the backend in the
application Docker image.

The Dockerfile uses Gunicorn to serve the application
on port 8080 inside the container.

The same frontend application is intended to support
the project's deployment models:

- Virtual Machine deployment.
- Docker container deployment.
- Kubernetes deployment.
- Hybrid deployment.

Deployment configuration and verification are shared
team responsibilities.

## 14. Version Control

Repository:

nadaahmed111/ExamRush

### Initial Frontend Development

Branch: feature/frontend

Commit: 932355e

Message:
Build initial frontend foundation and responsive dashboards

Initial pull request: #7

Related issue: #2 - Frontend Foundation & Dashboards

### Frontend-Backend Integration

Branch: integration/frontend-backend

The integration branch combines frontend development
with the backend examination APIs.

The latest backend examination changes were retrieved
from origin/feature/backend-exams and merged into
the integration branch.

### Integration Commits

| Commit | Description |
| --- | --- |
| 4a5694e | Add frontend rendering routes and instructor dashboard integration |
| 745d0a5 | Integrate instructor exam and question management with backend APIs |
| b01e010 | Integrate student dashboard and examination workflow with backend APIs |
| 84da930 | Integrate instructor grades, analytics, reporting and sidebar navigation |

The integration branch was successfully pushed
to GitHub.

The local and remote branches were synchronized,
and the working tree was clean after the push.

The integration branch has not been merged into main
as part of this milestone.

## 15. Code Verification

The following checks were performed on December 13, 2026.

### Python Syntax

```bash
python -m py_compile app/app.py
```

Result: Passed without syntax errors.

### Python Dependencies

```bash
pip check
```

Result: No broken requirements found.

### JavaScript Syntax

```bash
node --check app/static/js/main.js
node --check app/static/js/student.js
node --check app/static/js/instructor-reports.js
```

Result: All three JavaScript files passed syntax verification.

### Git Verification

```bash
git diff --check
git diff --cached --check
git status
```

Git status after the integration push confirmed that
the working tree was clean and the local branch was
synchronized with the remote branch.

### Verification Summary

| Verification | Result |
| --- | --- |
| Initial frontend visual testing | Passed |
| Python syntax verification | Passed |
| Python dependency verification | Passed |
| Main JavaScript syntax | Passed |
| Student JavaScript syntax | Passed |
| Instructor reporting JavaScript syntax | Passed |
| Git commit and push | Passed |
| Integrated authentication testing | Pending |
| Integrated examination workflow testing | Pending |
| Integrated reporting and analytics testing | Pending |
| Shared deployment verification | Pending |

Syntax verification does not establish successful
end-to-end application functionality.

## 16. Team Integration Requirements

The frontend integration depends on coordination with
the backend, security and deployment team members.

### Backend - Haneen

- Confirm final API compatibility.
- Confirm database configuration.
- Provide dedicated test accounts.
- Support examination workflow testing.

### Security - Moaz

- Confirm final database role permissions.
- Review authentication and CSRF integration.
- Verify session security.
- Review security across deployment environments.

### Deployment - Omar

- Confirm deployment environment variables.
- Configure application and database connectivity.
- Support same-origin frontend and backend deployment.
- Provide a working environment for integration testing.

## 17. Known Integration Issues

The following differences were identified during
integration review:

1. The existing deployment initialization script grants
   SELECT permissions on only three database tables.

2. The backend permission script targets examrush_app,
   while the deployment configuration uses examrush_user.

3. The backend test account script requires examrush_fresh
   or examrush_test, while the deployment configuration
   uses examrush_db.

These differences require team coordination before
full integration testing.

No shared database permissions were modified during
frontend development.

The backend also does not currently provide examination
metadata update/delete, registration, answer autosave
or student answer-review endpoints.

## 18. Remaining Testing Requirements

The following tests must be performed using the
integrated application and a dedicated test database:

- Student and instructor login.
- Invalid credentials.
- Logout and session expiration.
- Role-based access control.
- CSRF validation.
- Examination creation.
- Question creation, editing and deletion.
- Examination publishing and closing.
- Student examination start and resume.
- Countdown timer and deadline enforcement.
- Examination submission and automatic grading.
- Student results and history.
- Instructor submission details.
- CSV export.
- Examination analytics.
- Question and topic performance.
- Responsive interface behavior.
- Application behavior across deployment models.

## 19. Current Milestone Status

The initial frontend foundation and frontend-backend
integration code have been implemented.

The implementation includes authentication, instructor
examination management, student examination workflows,
reporting, analytics and navigation.

Python and JavaScript syntax verification and Python
dependency verification were completed successfully.

The integration branch has been committed and pushed
to GitHub.

Final functional testing, database permission alignment,
shared deployment verification and pull request review
remain pending before the project can be considered
fully integrated and deployment-ready.