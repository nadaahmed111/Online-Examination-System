
// ========================================
// ExamRush Student Frontend Integration
// ========================================

(() => {

    let activeExamId = null;
    let examDeadline = null;
    let countdownInterval = null;
    let submitting = false;
    let starting = false;

    const get = id => document.getElementById(id);

    function setText(id, value) {
        get(id).textContent = value;
    }

    function formatDate(value) {

        if (!value) return "—";

        const date = new Date(value);

        return Number.isNaN(date.getTime())
            ? "—"
            : date.toLocaleString();
    }

    function percentage(score, total) {

        if (!total) return 0;

        return (score / total) * 100;
    }

    function handleError(error, messageId) {

        if (error.status === 401) {

            window.location.replace("/portal/login");
            return;
        }

        setText(messageId, error.message);
    }

    function emptyTable(body, columns, message) {

        const row = body.insertRow();
        const cell = row.insertCell();

        cell.colSpan = columns;
        cell.textContent = message;
    }

    function createButton(label, handler) {

        const button = document.createElement("button");

        button.type = "button";
        button.className = "btn btn-primary";
        button.textContent = label;

        button.addEventListener("click", handler);

        return button;
    }


    // ========================================
    // Load Student Dashboard
    // ========================================

    async function loadStudentDashboard() {

        try {

            const [exams, results, history] =
                await Promise.all([

                    api("/student/exams"),
                    api("/student/results"),
                    api("/student/history")

                ]);

            setText(
                "studentAvailableExams",
                exams.length
            );

            setText(
                "studentCompletedExams",
                results.length
            );

            const average = results.length
                ? results.reduce((sum, result) => {

                    return sum + percentage(
                        result.score,
                        result.total_questions
                    );

                }, 0) / results.length
                : 0;

            setText(
                "studentAverageScore",
                average.toFixed(1) + "%"
            );

            const passed = results.filter(result =>

                percentage(
                    result.score,
                    result.total_questions
                ) >= 50

            ).length;

            setText("studentPassedExams", passed);

            renderAvailableExams(exams, history);
            renderResults(results);
            renderHistory(history);

            setText("studentDashboardMessage", "");

        } catch (error) {

            handleError(
                error,
                "studentDashboardMessage"
            );
        }
    }


    // ========================================
    // Available Examinations
    // ========================================

    function renderAvailableExams(exams, history) {

        const body = get("studentExamsBody");

        body.replaceChildren();

        if (!exams.length) {

            emptyTable(
                body,
                4,
                "No available examinations."
            );

            return;
        }

        exams.forEach(exam => {

            const row = body.insertRow();

            row.insertCell().textContent =
                exam.title;

            row.insertCell().textContent =
                exam.instructor_name || "—";

            row.insertCell().textContent =
                exam.duration_minutes + " min";

            const attempt = history.find(item =>

                item.exam_id === exam.exam_id &&
                item.status === "in_progress" &&
                Date.parse(item.expires_at) > Date.now()

            );

            const button = createButton(

                attempt ? "Resume Exam" : "Start Exam",

                () => startExam(
                    exam.exam_id,
                    exam.title,
                    button
                )
            );

            row.insertCell().appendChild(button);
        });
    }


    // ========================================
    // Start or Resume Examination
    // ========================================

    async function startExam(examId, title, button) {

        if (starting || submitting) return;

        if (activeExamId !== null) {

            if (activeExamId === examId) {

                get("studentExamPanel")
                    .scrollIntoView({
                        behavior: "smooth"
                    });

            } else {

                setText(
                    "studentDashboardMessage",
                    "Finish your current exam first."
                );
            }

            return;
        }

        starting = true;

        const originalLabel = button.textContent;
        button.disabled = true;
        button.textContent = "Opening exam...";

        setText(
            "studentDashboardMessage",
            "Opening examination..."
        );

        try {

            await api(
                `/student/exams/${examId}/start`,
                "POST"
            );

            const exam = await api(
                `/student/exams/${examId}/questions`
            );

            const deadline = Date.parse(
                exam.expires_at
            );

            if (!Number.isFinite(deadline)) {

                throw new Error(
                    "Invalid examination deadline."
                );
            }

            activeExamId = examId;
            examDeadline = deadline;

            get("studentResultPanel").hidden = true;
            get("studentExamPanel").hidden = false;

            setText("activeExamTitle", title);
            setText("studentExamMessage", "");

            get("submitExamButton").disabled = false;

            renderQuestions(exam.questions);
            startCountdown();

            setText("studentDashboardMessage", "");

            get("studentExamPanel").scrollIntoView({
                behavior: "smooth"
            });

        } catch (error) {

            handleError(
                error,
                "studentDashboardMessage"
            );

        } finally {

            starting = false;
            button.disabled = false;
            button.textContent = originalLabel;
        }
    }


    // ========================================
    // Display Examination Questions
    // ========================================

    function renderQuestions(questions) {

        const container =
            get("studentQuestionsContainer");

        container.replaceChildren();

        questions.forEach((question, index) => {

            const card =
                document.createElement("fieldset");

            card.className = "student-question-card";

            const heading =
                document.createElement("legend");

            heading.textContent =
                `${index + 1}. ${question.question_text}`;

            card.appendChild(heading);

            ["A", "B", "C", "D"].forEach(letter => {

                const label =
                    document.createElement("label");

                label.className =
                    "student-answer-option";

                const input =
                    document.createElement("input");

                input.type = "radio";
                input.name = `q_${question.question_id}`;
                input.value = letter;

                const optionText =
                    question[
                        `option_${letter.toLowerCase()}`
                    ];

                label.appendChild(input);

                label.appendChild(
                    document.createTextNode(
                        `${letter}. ${optionText}`
                    )
                );

                card.appendChild(label);

            });

            container.appendChild(card);
        });
    }


    // ========================================
    // Examination Countdown
    // ========================================

    function startCountdown() {

        clearInterval(countdownInterval);

        function updateCountdown() {

            const remaining = Math.max(
                0,
                Math.ceil(
                    (examDeadline - Date.now()) / 1000
                )
            );

            const minutes = Math.floor(
                remaining / 60
            );

            const seconds = remaining % 60;

            setText(

                "examCountdown",

                String(minutes).padStart(2, "0") +
                ":" +
                String(seconds).padStart(2, "0")

            );

            get("examCountdown").classList.toggle(
                "timer-warning",
                remaining <= 60
            );

            if (remaining === 0) {

                clearInterval(countdownInterval);

                get("submitExamButton").disabled = true;

                get("studentQuestionsContainer")
                    .querySelectorAll("input")
                    .forEach(input => {

                        input.disabled = true;

                    });

                setText(
                    "studentExamMessage",
                    "Time has expired. The examination is closed."
                );

                activeExamId = null;

                loadStudentDashboard();
            }
        }

        countdownInterval = setInterval(
            updateCountdown,
            1000
        );

        updateCountdown();
    }


    // ========================================
    // Submit Examination Answers
    // ========================================

    async function submitExam(event) {

        event.preventDefault();

        if (
            submitting ||
            activeExamId === null
        ) return;

        if (Date.now() >= examDeadline) {

            setText(
                "studentExamMessage",
                "The examination deadline has passed."
            );

            return;
        }

        const confirmed = window.confirm(
            "Are you sure you want to submit your exam?"
        );

        if (!confirmed) return;

        if (Date.now() >= examDeadline) return;

        submitting = true;

        const examId = activeExamId;
        const button = get("submitExamButton");

        button.disabled = true;
        button.textContent = "Submitting answers...";

        setText("studentExamMessage", "");

        const answers = {};

        const selected = get("studentExamForm")
            .querySelectorAll(
                'input[type="radio"]:checked'
            );

        selected.forEach(input => {

            const questionId =
                input.name.replace("q_", "");

            answers[questionId] = input.value;
        });

        try {

            const result = await api(

                `/student/exams/${examId}/submit`,

                "POST",

                { answers }

            );

            clearInterval(countdownInterval);

            activeExamId = null;

            get("studentExamPanel").hidden = true;

            displayExamResult(result);

            await loadStudentDashboard();

        } catch (error) {

            handleError(
                error,
                "studentExamMessage"
            );

            if (
                error.status === 409 ||
                error.status === 403
            ) {

                clearInterval(countdownInterval);

                activeExamId = null;

                await loadStudentDashboard();
            }

        } finally {

            submitting = false;

            button.disabled =
                activeExamId === null ||
                Date.now() >= examDeadline;

            button.textContent = "Submit Exam";
        }
    }


    // ========================================
    // Automatic Grading Results
    // ========================================

    function displayExamResult(result) {

        get("studentResultPanel").hidden = false;

        setText(
            "studentResultMessage",
            result.message || "Exam submitted successfully."
        );

        setText(

            "examResultScore",

            `${result.score} / ${result.total_questions}`

        );

        const grade = Number(result.percentage);

        setText(
            "examResultPercentage",
            grade.toFixed(1) + "%"
        );

        setText(
            "examResultStatus",
            grade >= 50 ? "Passed" : "Failed"
        );

        get("studentResultPanel").scrollIntoView({
            behavior: "smooth"
        });
    }


    // ========================================
    // Previous Examination Results
    // ========================================

    function renderResults(results) {

        const body = get("studentResultsBody");

        body.replaceChildren();

        if (!results.length) {

            emptyTable(
                body,
                5,
                "No examination results yet."
            );

            return;
        }

        results.forEach(result => {

            const row = body.insertRow();

            const grade = percentage(
                result.score,
                result.total_questions
            );

            row.insertCell().textContent =
                result.exam;

            row.insertCell().textContent =
                `${result.score} / ${result.total_questions}`;

            row.insertCell().textContent =
                grade.toFixed(1) + "%";

            row.insertCell().textContent =
                grade >= 50 ? "Passed" : "Failed";

            row.insertCell().textContent =
                formatDate(result.submitted_at);

        });
    }


    // ========================================
    // Examination History
    // ========================================

    function renderHistory(history) {

        const body = get("studentHistoryBody");

        body.replaceChildren();

        if (!history.length) {

            emptyTable(
                body,
                5,
                "No examination history yet."
            );

            return;
        }

        history.forEach(item => {

            const row = body.insertRow();

            row.insertCell().textContent =
                item.title;

            row.insertCell().textContent =
                item.status.replaceAll("_", " ");

            row.insertCell().textContent =

                item.score === null ||
                item.score === undefined

                    ? "—"

                    : `${item.score} / ${item.total_questions}`;

            row.insertCell().textContent =
                formatDate(item.started_at);

            const actionCell = row.insertCell();

            if (
                item.status === "in_progress" &&
                Date.parse(item.expires_at) > Date.now()
            ) {

                actionCell.appendChild(

                    createButton(
                        "Resume Exam",
                        () => startExam(
                            item.exam_id,
                            item.title
                        )
                    )

                );

            } else {

                actionCell.textContent = "—";
            }

        });
    }


    // ========================================
    // Initialize Student Dashboard
    // ========================================

    document.addEventListener(
        "DOMContentLoaded",
        () => {

            const form = get("studentExamForm");

            if (!form) return;

            form.addEventListener(
                "submit",
                submitExam
            );

            loadStudentDashboard();
        }
    );

})();
