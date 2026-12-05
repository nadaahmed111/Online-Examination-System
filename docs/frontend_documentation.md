# ExamRush — Frontend Documentation

## 1. Overview
ExamRush is a university examination and results platform. This milestone establishes the initial frontend foundation for the login page, instructor dashboard and student dashboard.

## 2. Technologies
- HTML5: page structure.
- CSS3: styling and responsive layouts.
- Jinja2: reusable templates and template variables.
- Flask: local template rendering and preview testing.
- JavaScript: placeholder file for future functionality.
- Git and GitHub: version control and collaboration.
- VS Code and Ubuntu on VMware Workstation: development environment.

## 3. Frontend file structure
```text
app/
├── static/
│   ├── css/style.css
│   └── js/main.js
└── templates/
    ├── base.html
    ├── dashboard_layout.html
    ├── login.html
    ├── components/
    │   ├── navbar.html
    │   └── sidebar.html
    ├── instructor/dashboard.html
    └── student/dashboard.html
```

## 4. Implementation
### Shared templates and components
- `base.html`: shared HTML foundation.
- `dashboard_layout.html`: reusable dashboard layout.
- `navbar.html`: page heading and user information.
- `sidebar.html`: portal navigation.
- `style.css`: consistent colors, typography, cards, buttons, tables and responsive styling.
- `main.js`: empty placeholder for future JavaScript functionality at the initial commit.

### Login page
The page presents the ExamRush branding, platform introduction, email and password fields, and a sign-in button. Authentication is pending backend integration.

### Instructor dashboard
The dashboard contains summary cards for total exams, published exams, total students and submissions. It includes a recent exams table, exam status indicators and navigation for creating and managing exams, student grades and analytics. Displayed statistics and exam records are demonstration data.

### Student dashboard
The student interface presents available exam cards with course codes, exam names, durations, question counts and Start Exam buttons. Exam retrieval and submission are pending backend integration.

## 5. Responsive design
CSS media queries adapt the layouts for smaller screens. Dashboard cards stack vertically, navigation adapts to the available width, and the login page changes to a vertical layout. Mobile table overflow handling was added; final mobile table usability should be checked during integration.

## 6. Testing
Manual visual testing was performed using Firefox inside the Ubuntu VM, including desktop and responsive mobile previews (390 × 844 pixels). Local Flask preview requests for the instructor page and static assets returned successful HTTP responses. The screenshots demonstrate the initial page layouts; they do not establish functional authentication, database connectivity, grading or end-to-end exam workflows.

## 7. Version control
- Repository: `nadaahmed111/ExamRush`
- Branch: `feature/frontend`
- Initial frontend commit: `932355e`
- Commit message: `Build initial frontend foundation and responsive dashboards`
- Initial commit: 9 files, 1,200 insertions.
- Pull request: [#7](https://github.com/nadaahmed111/ExamRush/pull/7), targeting `main`.
- Related issue: [#2 — Frontend Foundation & Dashboards](https://github.com/nadaahmed111/ExamRush/issues/2).

The initial frontend commit did not modify `app/app.py`, `app/requirements.txt` or `app/Dockerfile`. The pull request was opened and a reviewer assigned; merge approval was not yet confirmed at the time of documentation.

## 8. Pending backend integration
| Frontend feature | Required backend functionality |
| --- | --- |
| Login and logout | Authentication and sessions |
| User information | User identity and role data |
| Dashboard statistics | Database queries |
| Create and manage exams | Exam management routes |
| Start exam | Exam retrieval and submission |
| Student grades | Grading and results retrieval |
| Analytics | Aggregated performance data |

## 9. Next steps
1. Review and merge the initial frontend pull request according to the team workflow.
2. Coordinate route names, data structures and authentication requirements with the backend team.
3. Replace demonstration data with backend-provided values.
4. Connect forms, buttons and navigation to implemented routes.
5. Test the integrated application, including responsive behavior and error handling.

## 10. Milestone status
The initial frontend foundation is implemented, visually tested and pushed to GitHub. Functional backend integration and full system testing remain pending.
