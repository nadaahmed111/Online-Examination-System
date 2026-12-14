# Online Examination System (OES)

### An AI-Enhanced, Scalable and Fault-Tolerant University Examination Portal

**Course:** CET322 - Cloud Computing  
**University:** El Sewedy University of Technology  
**Semester:** Fall 2026  

---

## 1. Project Overview

Online Examination System (OES) is a cloud-based university examination and results portal designed to provide a secure, scalable and reliable online examination experience.

The system enables instructors to create, manage and publish MCQ examinations directly through the website, review student submissions and grades, and analyze academic performance.

Students can access available examinations, submit their answers and receive automatically calculated results.

The project focuses on implementing and comparing four cloud deployment models while incorporating cybersecurity and artificial intelligence capabilities.

## 2. Project Objectives

- Develop a functional university examination portal.
- Support simultaneous student requests and examination submissions.
- Evaluate application scalability and availability.
- Investigate fault tolerance and automatic recovery.
- Ensure database persistence.
- Compare performance and resource utilization across deployment models.
- Protect examination data, student records and credentials.
- Integrate AI-powered educational features.

## 3. Planned System Functionalities

### Instructor Portal

- Secure authentication.
- Instructor dashboard.
- Dynamic examination creation.
- MCQ question management.
- Examination duration configuration.
- Draft and published examinations.
- Student submission monitoring.
- Individual grade reviewing.
- Student answer reviewing.
- Performance analytics.
- Grade export.
- Future AI-powered features.

### Student Portal

- Secure authentication.
- Student dashboard.
- Available examinations.
- Examination instructions.
- Timed examination interface.
- Answer submission.
- Automatic MCQ grading.
- Examination results.
- Examination history.
- Future AI-powered features.

## 4. Cloud Deployment Models

| Deployment Model | Description |
|---|---|
| Virtual Machines | Application and database running natively on virtual machine infrastructure. |
| Docker Containers | Application and database running in separate Docker containers. |
| Kubernetes | Containerized application and database managed through Kubernetes. |
| Hybrid Deployment | Proposed architecture combining Kubernetes application Pods with a PostgreSQL database hosted on a separate VM. |

All four deployment models will use the same core application.

## 5. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript, Jinja |
| Backend | Python Flask |
| Database | PostgreSQL 18 |
| Application Server | Gunicorn |
| Reverse Proxy | Nginx |
| Virtualization | VMware Workstation |
| Operating System | Ubuntu |
| Containerization | Docker |
| Deployment Automation | Docker Compose |
| Container Orchestration | Kubernetes, Minikube |
| Version Control | Git and GitHub |
| Performance Testing | Locust (proposed) |
| Cybersecurity | OWASP ZAP, Trivy, Bandit and other relevant tools |
| Artificial Intelligence | Pending team decision |

## 6. Current Project Status — Phase I

The initial infrastructure prototype has been implemented successfully.

### Completed

- [x] Ubuntu virtual machine setup.
- [x] GitHub repository creation.
- [x] GitHub SSH configuration on the integration VM.
- [x] Initial PostgreSQL database schema.
- [x] Synthetic test dataset.
- [x] Initial Flask application.
- [x] Application Dockerfile.
- [x] PostgreSQL Docker container.
- [x] Application Docker container.
- [x] Docker networking.
- [x] Persistent database storage.
- [x] Application-to-database communication.
- [x] Browser access from the host machine.
- [x] Database persistence verification after restart.

### Planned

- [ ] Complete frontend development.
- [ ] Complete backend development.
- [ ] Dynamic instructor examination creation.
- [ ] Authentication and authorization.
- [ ] Docker Compose configuration.
- [ ] Native VM application deployment.
- [ ] Kubernetes deployment.
- [ ] Hybrid deployment.
- [ ] Cybersecurity implementation and testing.
- [ ] AI integration.
- [ ] Comparative performance testing.
- [ ] Final documentation and presentation.

The current application is an infrastructure prototype, not the final examination website.

## 7. Current Database

The initial PostgreSQL database contains five tables:

| Table | Purpose |
|---|---|
| students | Student information |
| exams | Examination information |
| questions | MCQ questions and correct answers |
| submissions | Student examination submissions and grades |
| answers | Individual student answers |

### Synthetic Test Dataset

| Record Type | Count |
|---|---:|
| Students | 1,000 |
| Examinations | 5 |
| Questions | 50 |
| Initial Submissions | 0 |
| Initial Answers | 0 |

All initial student records are synthetic.

The existing examinations and questions are temporary infrastructure testing data. In the final system, instructors must create examinations dynamically through the website.

The database schema will be extended to support instructor accounts, authentication, examination timing, ownership and additional application requirements.

## 8. Existing Docker Configuration

| Component | Configuration |
|---|---|
| Application Container | examrush-app |
| Application Image | examrush-app:1.0 |
| Database Container | examrush-db |
| Database Image | postgres:18 |
| Application Port | 8080 |
| Database Port | 5432 (internal) |
| Database Name | examrush_db |
| Database User | examrush_user |
| Docker Network | examrush_network |
| Persistent Volume | examrush_pgdata |
| Volume Mount | /var/lib/postgresql |
| Restart Policy | unless-stopped |

The existing Flask prototype retrieves database record counts to demonstrate successful application-to-database communication.

## 9. Repository Structure

The public-facing project name is Online Examination System (OES). Existing repository paths and internal identifiers retain the legacy `ExamRush` / `examrush` names for deployment compatibility.

    Online-Examination-System/
    ├── app/
    │   ├── app.py
    │   ├── Dockerfile
    │   ├── requirements.txt
    │   ├── templates/
    │   └── static/
    ├── database/
    │   ├── schema.sql
    │   └── seed.sql
    ├── vm/
    ├── docker/
    ├── k8s/
    ├── hybrid/
    ├── tests/
    ├── docs/
    └── README.md

Additional folders, including `security/` and the future AI module, will be introduced during development.

## 10. Team Members and Responsibilities

| Member | Primary Responsibility |
|---|---|
| Nada Ahmed | Team leadership, Kubernetes application deployment and system integration |
| Khadija | Frontend development and UI/UX |
| Haneen | Backend development and database management |
| Omar | Native VM deployment and Docker Compose |
| Moaz | Kubernetes database infrastructure and cybersecurity |
| Toumas | Hybrid deployment and comparative performance testing |

AI responsibilities will be assigned after the team finalizes the AI features.

## 11. GitHub Branches

| Member | Assigned Branch |
|---|---|
| Nada | feature/k8s-app |
| Khadija | feature/frontend |
| Haneen | feature/backend |
| Omar | feature/vm-docker |
| Moaz | feature/k8s-infra |
| Moaz | feature/security |
| Toumas | feature/hybrid |
| Toumas | feature/performance-testing |

The main branch contains the shared, reviewed project code.

## 12. Getting Started

### Clone the Repository

    git clone https://github.com/nadaahmed111/Online-Examination-System.git
    cd Online-Examination-System

Repository access requires accepting the GitHub collaborator invitation and configuring personal GitHub authentication.

### Create Your Assigned Branch

    git switch main
    git pull origin main
    git switch -c feature/your-assigned-branch
    git push -u origin feature/your-assigned-branch

If the assigned branch already exists remotely, fetch and switch to it instead of creating another branch.

### Commit Your Changes

    git add <assigned-files>
    git commit -m "Describe your changes"
    git push

Open a Pull Request on GitHub to submit your changes for review.

### Synchronize Your Branch

    git fetch origin
    git merge origin/main

Commit or safely preserve unfinished changes before synchronizing.

## 13. Running the Application

The Phase I prototype currently uses manually configured Docker containers.

Docker Compose configuration is under development.

Once the Docker Compose configuration is completed and merged, team members will be able to configure their local environment variables and start the application using:

    cd docker
    docker compose up -d --build

The expected application endpoint is:

    http://localhost:8080

When Docker runs inside a VM, the host machine may need to access the application using the VM's IP address.

Complete setup instructions will be added by the VM and Docker deployment owner.

## 14. Cybersecurity

The project will incorporate security controls across the application, database and cloud infrastructure.

Planned security features include:

- Secure password hashing.
- Role-based access control.
- Student grade privacy.
- Instructor examination ownership validation.
- SQL injection prevention.
- XSS and CSRF protection.
- Server-side input validation.
- Protected examination answer keys.
- Server-side examination timing.
- Duplicate submission prevention.
- Secure credential management.
- Least-privilege database access.
- Restricted network access.
- Container vulnerability scanning.
- Authorized application security testing.
- Security audit logging.

Security requirements will be coordinated between Moaz and the corresponding development and deployment owners.

## 15. Artificial Intelligence

OES will include AI-powered educational capabilities.

Potential features include:

- Lecture-based examination generation using RAG.
- Intelligent question banks.
- Semantic duplicate question detection.
- AI-assisted examination quality assessment.
- Personalized learning recommendations.
- Student performance analysis.
- Machine learning-based performance prediction.

The final AI features, technologies and assigned responsibilities are pending team discussion and confirmation of course requirements.

The AI module should remain independent of essential examination and grading functionality.

## 16. Performance Evaluation

The four deployment models will be evaluated using comparable application versions, datasets, workloads and resource allocations.

Planned evaluation metrics include:

- Response time.
- Throughput.
- Concurrent user capacity.
- Error rate.
- CPU utilization.
- Memory utilization.
- Scalability.
- Failure recovery time.
- Data persistence.

Performance and reliability claims must be supported by actual testing results.

## 17. Development Roadmap

| Stage | Expected Outcome |
|---|---|
| Phase I | Initial infrastructure and working prototype |
| Parallel Development | Frontend, backend, deployment configurations and security requirements |
| System Integration | Complete examination portal with selected AI features |
| Final Deployment | Application running across all four deployment models |
| Evaluation | Performance, scalability, security and recovery testing |
| Final Delivery | Documentation, presentation and project demonstration |

## 18. Contribution Guidelines

- Work on your assigned GitHub branch.
- Do not push directly to main.
- Submit changes through Pull Requests.
- Coordinate before modifying another member's assigned files.
- Build on the existing project rather than creating independent applications.
- Keep code simple, maintainable and documented.
- Test your changes before submitting them.
- Save screenshots and evidence of successful implementation.
- Report dependencies and blockers to the team.
- Never commit passwords, API keys, private SSH keys or actual environment files.
- Never delete persistent database volumes without coordination.
- Use synthetic data for development and testing.

## Project Principle

**One Application. Four Deployment Models. Secure and Intelligent Examination Experience.**

---

Online Examination System (OES) — CET322 Cloud Computing Course Project, Fall 2026.
