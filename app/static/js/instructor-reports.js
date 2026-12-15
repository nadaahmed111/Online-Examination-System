// ========================================
// ExamRush Instructor Reports
// ========================================

document.addEventListener("DOMContentLoaded", () => {

    const gradesSelect =
        document.getElementById("gradesExamSelect");

    const analyticsSelect =
        document.getElementById("analyticsExamSelect");

    if (!gradesSelect || !analyticsSelect) return;

    const gradesMessage =
        document.getElementById("gradesMessage");

    const analyticsMessage =
        document.getElementById("analyticsMessage");

    const exportButton =
        document.getElementById("exportGradesButton");

    const gradesBody =
        document.getElementById("gradesTableBody");

    const detailsSection =
        document.getElementById("submissionDetailsSection");

    let gradesRequest = 0;
    let analyticsRequest = 0;
    let detailsRequest = 0;


    // ========================================
    // Helper Functions
    // ========================================

    function percentage(value) {

        if (value === null || value === undefined) {
            return "—";
        }

        return `${Number(value).toFixed(1)}%`;
    }


    function formatDate(value) {

        if (!value) return "—";

        const date = new Date(value);

        return Number.isNaN(date.getTime())
            ? value
            : date.toLocaleString();
    }


    function handleError(error, element) {

        if (error.status === 401) {

            window.location.replace("/portal/login");
            return;
        }

        element.textContent = error.message;
    }


    function addRow(table, values) {

        const row = table.insertRow();

        values.forEach(value => {

            row.insertCell().textContent =
                value ?? "—";

        });

        return row;
    }


    function emptyTable(table, columns, message) {

        table.replaceChildren();

        const row = table.insertRow();
        const cell = row.insertCell();

        cell.colSpan = columns;
        cell.textContent = message;
    }


    // ========================================
    // Load Instructor Exams
    // ========================================

    async function loadReportExams() {

        try {

            const exams = await api("/instructor/exams");

            [gradesSelect, analyticsSelect].forEach(select => {

                select.replaceChildren(
                    new Option("Select an exam", "")
                );

                exams.forEach(exam => {

                    select.add(
                        new Option(
                            exam.title,
                            exam.exam_id
                        )
                    );

                });

            });

            if (exams.length === 0) {

                gradesMessage.textContent =
                    "No exams available.";

                analyticsMessage.textContent =
                    "No exams available.";
            }

        } catch (error) {

            handleError(error, gradesMessage);
            handleError(error, analyticsMessage);
        }

    }


    // ========================================
    // Student Grades
    // ========================================

    async function loadGrades() {

        const request = ++gradesRequest;
        const examId = gradesSelect.value;

        ++detailsRequest;

        gradesBody.replaceChildren();

        detailsSection.hidden = true;
        exportButton.disabled = true;

        if (!examId) {

            gradesMessage.textContent =
                "Select an exam to view student grades.";

            return;
        }

        gradesMessage.textContent = "Loading grades...";

        try {

            const submissions = await api(
                `/instructor/exams/${examId}/submissions`
            );

            if (request !== gradesRequest) return;

            if (submissions.length === 0) {

                emptyTable(
                    gradesBody,
                    6,
                    "No student submissions yet."
                );

            } else {

                submissions.forEach(submission => {

                    const row = addRow(gradesBody, [

                        submission.student_id,

                        submission.student_name,

                        `${submission.score} / ${submission.total_questions}`,

                        percentage(submission.percentage),

                        formatDate(submission.submitted_at)

                    ]);

                    const cell = row.insertCell();

                    const button =
                        document.createElement("button");

                    button.type = "button";

                    button.className =
                        "btn btn-secondary";

                    button.textContent = "View Details";

                    button.addEventListener("click", () => {

                        loadSubmissionDetails(
                            examId,
                            submission.submission_id
                        );

                    });

                    cell.appendChild(button);

                });

            }

            gradesMessage.textContent =
                `${submissions.length} submission(s) found.`;

            exportButton.disabled = false;

        } catch (error) {

            if (request !== gradesRequest) return;

            handleError(error, gradesMessage);
        }

    }


    // ========================================
    // Individual Submission Details
    // ========================================

    async function loadSubmissionDetails(
        examId,
        submissionId
    ) {

        const request = ++detailsRequest;

        const summary =
            document.getElementById("submissionSummary");

        const answersContainer =
            document.getElementById("submissionAnswers");

        const message =
            document.getElementById(
                "submissionDetailsMessage"
            );

        detailsSection.hidden = false;

        summary.replaceChildren();
        answersContainer.replaceChildren();

        message.textContent =
            "Loading submission details...";

        try {

            const submission = await api(
                `/instructor/exams/${examId}/submissions/${submissionId}`
            );

            if (request !== detailsRequest) return;

            const heading =
                document.createElement("h3");

            heading.textContent =
                submission.student_name;

            const score =
                document.createElement("p");

            score.textContent =
                `Score: ${submission.score} / ` +
                `${submission.total_questions} ` +
                `(${percentage(submission.percentage)})`;

            const date =
                document.createElement("p");

            date.textContent =
                `Submitted: ${formatDate(submission.submitted_at)}`;

            summary.append(heading, score, date);

            submission.answers.forEach((answer, index) => {

                const card =
                    document.createElement("div");

                card.className = "report-answer-card";

                const question =
                    document.createElement("h4");

                question.textContent =
                    `${index + 1}. ${answer.question_text}`;

                card.appendChild(question);

                ["A", "B", "C", "D"].forEach(letter => {

                    const option =
                        document.createElement("p");

                    const key =
                        `option_${letter.toLowerCase()}`;

                    option.textContent =
                        `${letter}. ${answer[key]}`;

                    if (letter === answer.correct_answer) {

                        option.classList.add(
                            "report-correct"
                        );
                    }

                    if (
                        letter === answer.selected_answer &&
                        !answer.is_correct
                    ) {

                        option.classList.add(
                            "report-incorrect"
                        );
                    }

                    card.appendChild(option);

                });

                const selected =
                    document.createElement("p");

                selected.textContent =
                    `Student answer: ${answer.selected_answer || "Unanswered"}`;

                const correct =
                    document.createElement("p");

                correct.textContent =
                    `Correct answer: ${answer.correct_answer}`;

                const result =
                    document.createElement("strong");

                result.textContent =
                    answer.is_correct
                        ? "Correct"
                        : "Incorrect";

                result.className =
                    answer.is_correct
                        ? "report-correct"
                        : "report-incorrect";

                card.append(selected, correct, result);

                if (answer.explanation) {

                    const explanation =
                        document.createElement("p");

                    explanation.textContent =
                        `Explanation: ${answer.explanation}`;

                    card.appendChild(explanation);
                }

                answersContainer.appendChild(card);

            });

            message.textContent = "";

            detailsSection.scrollIntoView({
                behavior: "smooth"
            });

        } catch (error) {

            if (request !== detailsRequest) return;

            handleError(error, message);
        }

    }


    // ========================================
    // CSV Export
    // ========================================

    exportButton.addEventListener("click", () => {

        const examId = gradesSelect.value;

        if (!examId) return;

        window.location.href =
            `/instructor/exams/${examId}/export`;

    });


    // ========================================
    // Exam Analytics
    // ========================================

    const analyticsFields = {

        analyticsSubmissions: "total_submissions",
        analyticsAverage: "average_grade",
        analyticsHighest: "highest_grade",
        analyticsLowest: "lowest_grade",
        analyticsPassed: "passed_students",
        analyticsFailed: "failed_students",
        analyticsPassRate: "pass_rate",
        analyticsPassingGrade: "passing_grade"

    };


    function resetAnalytics() {

        Object.keys(analyticsFields).forEach(id => {

            document.getElementById(id).textContent = "—";

        });

        document.getElementById(
            "questionPerformanceBody"
        ).replaceChildren();

        document.getElementById(
            "topicPerformanceBody"
        ).replaceChildren();
    }


    async function loadAnalytics() {

        const request = ++analyticsRequest;
        const examId = analyticsSelect.value;

        resetAnalytics();

        if (!examId) {

            analyticsMessage.textContent =
                "Select an exam to view analytics.";

            return;
        }

        analyticsMessage.textContent =
            "Loading analytics...";

        try {

            const [analytics, performance] =
                await Promise.all([

                    api(
                        `/instructor/exams/${examId}/analytics`
                    ),

                    api(
                        `/instructor/exams/${examId}/performance`
                    )

                ]);

            if (request !== analyticsRequest) return;

            const percentageFields = [

                "average_grade",
                "highest_grade",
                "lowest_grade",
                "pass_rate",
                "passing_grade"

            ];

            Object.entries(analyticsFields).forEach(
                ([id, field]) => {

                    const value = analytics[field];

                    document.getElementById(id)
                        .textContent =
                        percentageFields.includes(field)
                            ? percentage(value)
                            : value ?? "—";

                }
            );

            renderQuestionPerformance(
                performance.question_performance
            );

            renderTopicPerformance(
                performance.topic_performance
            );

            analyticsMessage.textContent =
                "Analytics loaded successfully.";

        } catch (error) {

            if (request !== analyticsRequest) return;

            handleError(error, analyticsMessage);
        }

    }


    // ========================================
    // Question Performance
    // ========================================

    function renderQuestionPerformance(questions) {

        const table = document.getElementById(
            "questionPerformanceBody"
        );

        table.replaceChildren();

        if (questions.length === 0) {

            emptyTable(
                table,
                7,
                "No question performance data."
            );

            return;
        }

        questions.forEach(question => {

            addRow(table, [

                question.question_text,

                question.topic || "Uncategorized",

                question.difficulty || "—",

                question.total_answers,

                question.correct_answers,

                question.incorrect_answers,

                percentage(question.accuracy)

            ]);

        });

    }


    // ========================================
    // Topic Performance
    // ========================================

    function renderTopicPerformance(topics) {

        const table = document.getElementById(
            "topicPerformanceBody"
        );

        table.replaceChildren();

        if (topics.length === 0) {

            emptyTable(
                table,
                6,
                "No topic performance data."
            );

            return;
        }

        topics.forEach(topic => {

            addRow(table, [

                topic.topic,

                topic.question_count,

                topic.total_answers,

                topic.correct_answers,

                topic.incorrect_answers,

                percentage(topic.accuracy)

            ]);

        });

    }


    // ========================================
    // Event Listeners
    // ========================================

    gradesSelect.addEventListener(
        "change",
        loadGrades
    );

    analyticsSelect.addEventListener(
        "change",
        loadAnalytics
    );

    document.getElementById(
        "closeSubmissionDetails"
    ).addEventListener("click", () => {

        ++detailsRequest;
        detailsSection.hidden = true;

    });


    // Initialize Reports

    loadReportExams();

});