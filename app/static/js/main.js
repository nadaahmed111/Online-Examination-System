
// ========================================
// ExamRush Frontend API Integration
// ========================================

let csrfToken;
let selectedExamId = null;
let selectedExam = null;
let editingQuestionId = null;
let managementBusy = false;

const $ = id => document.getElementById(id);


// ========================================
// Central API Error Handling
// ========================================

function getApiErrorMessage(status, data) {

    const messages = {
        400: "Invalid request. Please check your input.",
        401: "Authentication required. Please log in.",
        403: "You do not have permission to perform this action.",
        404: "The requested resource was not found.",
        409: "This action cannot be completed in the current state.",
        429: "Too many requests. Please try again later.",
        500: "A server error occurred. Please try again later.",
        502: "The server is temporarily unavailable.",
        503: "The service is temporarily unavailable.",
        504: "The server took too long to respond."
    };

    if (status >= 500) {
        return messages[status] ||
            "A server error occurred. Please try again later.";
    }

    if (
        status === 400 &&
        data?.error === "CSRF validation failed"
    ) {
        return "Security token expired or invalid. Please try again.";
    }

    if (
        typeof data?.error === "string" &&
        data.error.trim()
    ) {
        return data.error;
    }

    return messages[status] ||
        `Request failed (HTTP ${status}).`;
}


// ========================================
// Network Request Handling
// ========================================

async function safeFetch(path, options = {}) {

    try {

        return await fetch(path, options);

    } catch (originalError) {

        const error = new Error(
            "Unable to connect to ExamRush. " +
            "Please check your connection and try again."
        );

        error.status = 0;
        error.cause = originalError;

        throw error;
    }
}


// ========================================
// CSRF Protection
// ========================================

async function refreshCsrf() {

    const response = await safeFetch("/csrf-token", {
        credentials: "same-origin",
        cache: "no-store"
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {

        const error = new Error(
            getApiErrorMessage(response.status, data)
        );

        error.status = response.status;
        error.details = data;

        throw error;
    }

    if (
        typeof data?.csrf_token !== "string" ||
        !data.csrf_token
    ) {
        throw new Error(
            "Unable to obtain a valid security token."
        );
    }

    csrfToken = data.csrf_token;
}


// ========================================
// Reusable API Request Function
// ========================================

async function api(path, method = "GET", body) {

    const headers = {
        "Accept": "application/json"
    };

    method = method.toUpperCase();

    if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {

        if (!csrfToken) {
            await refreshCsrf();
        }

        headers["X-CSRFToken"] = csrfToken;
    }

    if (body !== undefined) {
        headers["Content-Type"] = "application/json";
    }

    const response = await safeFetch(path, {

        method,
        headers,
        credentials: "same-origin",
        cache: "no-store",

        ...(body !== undefined
            ? { body: JSON.stringify(body) }
            : {})

    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {

        const error = new Error(
            getApiErrorMessage(response.status, data)
        );

        error.status = response.status;
        error.details = data;

        if (
            response.status === 400 &&
            data?.error === "CSRF validation failed"
        ) {
            csrfToken = undefined;
        }

        if (response.status === 401) {
            csrfToken = undefined;
        }

        throw error;
    }

    if (response.status === 204) {
        return {};
    }

    if (data === null) {
        throw new Error(
            "The server returned an invalid response. " +
            "Please try again later."
        );
    }

    return data;
}


// ========================================
// Login and Logout Functions
// ========================================

async function login(email, password) {

    await refreshCsrf();

    await api("/login", "POST", {
        email,
        password
    });

    csrfToken = undefined;

    await refreshCsrf();

    return await api("/profile");
}


async function logout() {

    await api("/logout", "POST");

    csrfToken = undefined;
}


// ========================================
// Message and Error Handling
// ========================================

function showMessage(id, text, isError = false) {

    const element = $(id);

    if (!element) return;

    element.textContent = text;

    element.classList.remove(
        "message-success",
        "message-error"
    );

    if (text) {
        element.classList.add(
            isError ? "message-error" : "message-success"
        );
    }
}


function handleError(id, error) {

    if (error.status === 401) {
        window.location.replace("/portal/login");
        return;
    }

    showMessage(id, error.message, true);
}


// ========================================
// Login Form Integration
// ========================================

function initializeLogin() {

    const form = $("loginForm");

    if (!form) return;

    const button = $("loginButton");
    const message = $("loginMessage");
    const originalButtonContent = button.innerHTML;

    form.addEventListener("submit", async event => {

        event.preventDefault();

        const email = $("email").value.trim();
        const password = $("password").value;

        button.disabled = true;
        button.textContent = "Signing in...";
        message.hidden = true;

        try {

            const user = await login(email, password);

            if (user.role === "instructor") {

                window.location.href =
                    "/portal/instructor";

            } else if (user.role === "student") {

                window.location.href =
                    "/portal/student";

            } else {

                throw new Error("Invalid user role.");
            }

        } catch (error) {

            message.textContent = error.message;
            message.style.color = "red";
            message.hidden = false;

        } finally {

            button.disabled = false;
            button.innerHTML = originalButtonContent;
        }

    });

    button.disabled = false;
}


// ========================================
// Logout Button Integration
// ========================================

function initializeLogout() {

    const button = $("logoutButton");
    const message = $("logoutMessage");

    if (!button) return;

    button.addEventListener("click", async () => {

        button.disabled = true;
        button.textContent = "Logging out...";

        if (message) message.hidden = true;

        try {

            await logout();

            window.location.replace("/portal/login");

        } catch (error) {

            if (error.status === 401) {

                window.location.replace("/portal/login");
                return;
            }

            if (message) {
                message.textContent = error.message;
                message.hidden = false;
            }

            button.disabled = false;
            button.textContent = "Log Out";
        }

    });
}


// ========================================
// Authenticated User Profile
// ========================================

async function loadProfile() {

    const profileName = $("profileName");

    if (!profileName) return;

    try {

        const profile = await api("/profile");

        profileName.textContent = profile.username;

        const navbarName =
            document.querySelector(".user-info strong");

        if (navbarName) {
            navbarName.textContent = profile.username;
        }

        const avatar =
            document.querySelector(".user-avatar");

        if (avatar) {
            avatar.textContent =
                profile.username.charAt(0).toUpperCase();
        }

    } catch (error) {

        handleError("dashboardMessage", error);
    }
}


// ========================================
// Instructor Dashboard
// ========================================

async function loadInstructorDashboard() {

    const tableBody = $("recentExamsBody");

    if (!tableBody) return;

    try {

        const [exams, results] = await Promise.all([
            api("/instructor/exams"),
            api("/instructor/results")
        ]);

        $("totalExams").textContent = exams.length;

        $("publishedExams").textContent =
            exams.filter(
                exam => exam.status.toLowerCase() === "published"
            ).length;

        const uniqueStudents = new Set(
            results.map(result => result.student_id)
        );

        $("totalStudents").textContent =
            uniqueStudents.size;

        $("totalSubmissions").textContent =
            results.length;

        tableBody.replaceChildren();

        if (exams.length === 0) {

            const row = tableBody.insertRow();
            const cell = row.insertCell();

            cell.colSpan = 4;
            cell.textContent = "No exams available.";

        } else {

            exams.forEach(exam => {

                const row = tableBody.insertRow();

                row.insertCell().textContent =
                    exam.title;

                row.insertCell().textContent =
                    `${exam.duration_minutes} min`;

                const statusCell = row.insertCell();

                const badge =
                    document.createElement("span");

                const status =
                    exam.status.toLowerCase();

                badge.classList.add("status-badge");

                if (["draft", "published", "closed"]
                    .includes(status)) {

                    badge.classList.add(
                        `status-${status}`
                    );
                }

                badge.textContent =
                    status.charAt(0).toUpperCase() +
                    status.slice(1);

                statusCell.appendChild(badge);

                const actionCell = row.insertCell();

                const button =
                    document.createElement("button");

                button.type = "button";

                button.className =
                    "btn btn-primary btn-small";

                button.textContent = "Manage";

                button.addEventListener("click", async () => {

                    if (managementBusy) return;

                    await loadExamDetails(exam.exam_id);

                    $("examManagementSection").scrollIntoView({
                        behavior: "smooth",
                        block: "start"
                    });

                });

                actionCell.appendChild(button);

            });
        }

        $("createExamButton").disabled = false;

        showMessage("dashboardMessage", "");

    } catch (error) {

        handleError("dashboardMessage", error);
    }
}


// ========================================
// Create Exam
// ========================================

function initializeCreateExam() {

    const form = $("createExamForm");

    if (!form) return;

    $("createExamButton").addEventListener("click", () => {

        if (managementBusy) return;

        $("examManagementSection").hidden = true;
        $("questionFormSection").hidden = true;

        selectedExamId = null;
        selectedExam = null;

        $("createExamSection").hidden = false;

        form.reset();

        showMessage("createExamMessage", "");

        $("examTitle").focus();
    });

    $("cancelCreateExam").addEventListener("click", () => {

        if (managementBusy) return;

        $("createExamSection").hidden = true;

        form.reset();
    });

    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (managementBusy) return;

        const button =
            form.querySelector('button[type="submit"]');

        const totalQuestions =
            Number($("examQuestionCount").value);

        if (!Number.isInteger(totalQuestions) ||
            totalQuestions < 1 ||
            totalQuestions > 200) {

            showMessage(
                "createExamMessage",
                "Enter between 1 and 200 questions."
            );

            return;
        }

        let createdExamId = null;

        const body = {

            title: $("examTitle").value.trim(),

            description:
                $("examDescription").value.trim(),

            duration_minutes:
                Number($("examDuration").value),

            required_questions: totalQuestions
        };

        managementBusy = true;
        button.disabled = true;

        const originalLabel = button.textContent;
        button.textContent = "Creating exam...";

        showMessage("createExamMessage", "");

        try {

            const result = await api(
                "/instructor/exams",
                "POST",
                body
            );

            form.reset();

            $("createExamSection").hidden = true;

            await loadInstructorDashboard();

            await loadExamDetails(result.exam_id);

            if (selectedExamId === result.exam_id &&
                selectedExam?.status === "draft") {

                createdExamId = result.exam_id;
            }

            showMessage(
                "examManagementMessage",
                "Exam created successfully."
            );

        } catch (error) {

            handleError("createExamMessage", error);

        } finally {

            button.textContent = originalLabel;
            button.disabled = false;
            managementBusy = false;

            if (createdExamId !== null &&
                selectedExamId === createdExamId) {

                batchTotal = totalQuestions;
                batchCurrent = 1;
                batchExamId = createdExamId;

                openQuestionForm();
            }
        }

    });
}


// ========================================
// Retrieve Exam Details and Questions
// ========================================

let detailsRequest = 0;

async function loadExamDetails(examId) {

    const request = ++detailsRequest;

    selectedExamId = examId;
    selectedExam = null;
    savedExamQuestions = [];

    $("createExamSection").hidden = true;
    $("questionFormSection").hidden = true;
    $("examManagementSection").hidden = false;

    $("selectedExamTitle").textContent = "Loading...";
    $("selectedExamDescription").textContent = "";
    $("selectedExamDuration").textContent = "";
    $("selectedExamStatus").textContent = "";
    $("selectedExamQuestionCount").textContent = "";

    $("questionList").replaceChildren();

    $("addQuestionButton").hidden = true;
    $("publishExamButton").hidden = true;
    $("closeExamButton").hidden = true;

    showMessage("examManagementMessage", "");

    try {

        const [exam, questions] = await Promise.all([

            api(`/instructor/exams/${examId}`),

            api(`/instructor/exams/${examId}/questions`)

        ]);

        if (request !== detailsRequest) return;

        selectedExam = exam;
        savedExamQuestions = questions;

        $("selectedExamTitle").textContent =
            exam.title;

        $("selectedExamDescription").textContent =
            exam.description || "No description.";

        $("selectedExamDuration").textContent =
            `${exam.duration_minutes} minutes`;

        $("selectedExamStatus").textContent =
            exam.status;

        $("selectedExamQuestionCount").textContent =
            exam.question_count;

        const isDraft = exam.status === "draft";

        $("addQuestionButton").hidden = !isDraft;

        $("publishExamButton").hidden = !isDraft;

        const required = exam.required_questions;
        const completed = exam.question_count;

        $("addQuestionButton").textContent =
            required == null
                ? "+ Add Question"
                : completed === 0
                    ? "Start Adding Questions"
                    : "Resume Exam";

        const isComplete = required == null
            ? completed > 0
            : completed === required;

        $("publishExamButton").disabled = !isComplete;

        const readyForReview =
            isDraft && required != null && isComplete;

        $("examReviewHeading").textContent =
            readyForReview ? "Final Exam Review" : "Exam Questions";

        $("examReviewMessage").hidden = !readyForReview;

        $("examReviewMessage").textContent =
            readyForReview
                ? `All ${required} questions are saved. Review your questions and correct answers before publishing.`
                : "";

        $("publishExamButton").title = isComplete
            ? "Publish Exam"
            : "Complete all required questions before publishing.";

        $("addQuestionButton").hidden =
            !isDraft ||
            (required != null && completed >= required);

        $("selectedExamQuestionCount").textContent =
            required == null
                ? completed
                : `${completed} / ${required}`;

        $("closeExamButton").hidden =
            exam.status !== "published";

        renderQuestions(questions, isDraft);

    } catch (error) {

        if (request !== detailsRequest) return;

        handleError("examManagementMessage", error);
    }
}


// ========================================
// Display Existing Questions
// ========================================

function renderQuestions(questions, isDraft) {

    const container = $("questionList");

    container.replaceChildren();

    if (questions.length === 0) {

        const message = document.createElement("p");

        message.className = "text-muted";
        message.textContent = "No questions added yet.";

        container.appendChild(message);

        return;
    }

    questions.forEach((question, index) => {

        const card = document.createElement("div");

        card.className = "question-card";

        const heading = document.createElement("h4");

        heading.textContent =
            `${index + 1}. ${question.question_text}`;

        card.appendChild(heading);

        ["A", "B", "C", "D"].forEach(letter => {

            const option = document.createElement("div");

            option.className = "question-option";

            option.textContent =
                `${letter}. ${question["option_" + letter.toLowerCase()]}`;

            if (letter === question.correct_answer) {

                option.classList.add("correct-option");
            }

            card.appendChild(option);
        });

        const metadata = document.createElement("p");

        metadata.className = "question-meta";

        metadata.textContent =
            `Topic: ${question.topic || "Not specified"} | ` +
            `Difficulty: ${question.difficulty || "Not specified"}`;

        card.appendChild(metadata);

        if (question.explanation) {

            const explanation =
                document.createElement("p");

            explanation.className = "question-meta";

            explanation.textContent =
                `Explanation: ${question.explanation}`;

            card.appendChild(explanation);
        }

        if (isDraft) {

            const actions = document.createElement("div");

            actions.className = "action-group";

            const editButton =
                document.createElement("button");

            editButton.type = "button";

            editButton.className =
                "btn btn-secondary btn-small";

            editButton.textContent = "Edit";

            editButton.addEventListener("click", () => {

                if (!managementBusy) {
                    openQuestionForm(question);
                }

            });

            const deleteButton =
                document.createElement("button");

            deleteButton.type = "button";

            deleteButton.className =
                "btn btn-danger btn-small";

            deleteButton.textContent = "Delete";

            deleteButton.addEventListener("click", () => {

                deleteQuestion(question.question_id);

            });

            actions.append(editButton, deleteButton);

            card.appendChild(actions);
        }

        container.appendChild(card);
    });
}


// ========================================
// Open Add / Edit Question Form
// ========================================


let savedExamQuestions = [];
let batchTotal = 0;
let batchCurrent = 0;
let batchExamId = null;

function openQuestionForm(question = null, wizard = false) {

    if (managementBusy ||
        selectedExam?.status !== "draft") return;

    $("questionForm").reset();

    editingQuestionId =
        question ? question.question_id : null;

    if (question && !wizard) {
        batchTotal = 0;
        batchCurrent = 0;
        batchExamId = null;
    }

    const inBatch = (!question || wizard) &&
        batchTotal > 0 &&
        batchExamId === selectedExamId;

    $("questionProgressSection").hidden = !inBatch;

    $("previousQuestionButton").hidden =
        !inBatch ||
        selectedExam.required_questions == null ||
        batchCurrent <= 1;

    if (inBatch) {

        const saved = selectedExam.required_questions != null
            ? Number(selectedExam.completed_questions)
            : batchCurrent - 1;

        $("questionProgressText").textContent =
            `${saved} of ${batchTotal} questions saved`;

        $("questionProgressBar").max = batchTotal;
        $("questionProgressBar").value = saved;
    }

    $("questionFormTitle").textContent =
        inBatch ? `Question ${batchCurrent} of ${batchTotal}` :
        question ? "Edit Question" :
        "Add Question";

    $("saveExitButton").hidden =
        !inBatch || selectedExam.required_questions == null;

    $("saveNextButton").textContent =
        inBatch
            ? (batchCurrent < batchTotal
                ? "Save & Next" : "Save & Review")
            : question ? "Save Changes" : "Save & Finish";

    [
        "questionText", "optionA", "optionB",
        "optionC", "optionD", "questionTopic",
        "questionDifficulty", "questionExplanation"
    ].forEach(id => {
        $(id).value = "";
    });

    $("correctAnswer").value = "A";

    if (question) {

        $("questionText").value =
            question.question_text;

        $("optionA").value = question.option_a;
        $("optionB").value = question.option_b;
        $("optionC").value = question.option_c;
        $("optionD").value = question.option_d;

        $("correctAnswer").value =
            question.correct_answer;

        $("questionTopic").value =
            question.topic || "";

        $("questionDifficulty").value =
            question.difficulty || "";

        $("questionExplanation").value =
            question.explanation || "";
    }

    showMessage("questionFormMessage", "");

    $("questionFormSection").hidden = false;

    $("questionFormSection").scrollIntoView({
        behavior: "smooth"
    });

    $("questionText").focus();
}


// ========================================
// Save Question
// ========================================

function initializeQuestionForm() {

    const form = $("questionForm");

    if (!form) return;

    $("addQuestionButton").addEventListener("click", () => {

        if (managementBusy ||
            selectedExam?.status !== "draft") return;

        if (selectedExam.required_questions != null) {

            const required =
                Number(selectedExam.required_questions);

            const completed =
                Number(selectedExam.completed_questions);

            if (completed >= required) return;

            batchTotal = required;
            batchCurrent = completed + 1;
            batchExamId = selectedExamId;

            openQuestionForm();
            return;
        }

        const input = window.prompt(
            "How many questions would you like to add?",
            "1"
        );

        if (input === null) return;

        const total = Number(input);

        if (!Number.isInteger(total) ||
            total < 1 || total > 200) {
            window.alert("Enter a number between 1 and 200.");
            return;
        }

        batchTotal = total;
        batchCurrent = 1;
        batchExamId = selectedExamId;

        openQuestionForm();

    });

    $("previousQuestionButton").addEventListener("click", () => {

        if (managementBusy || batchCurrent <= 1) return;

        const previous = savedExamQuestions[batchCurrent - 2];

        if (!previous) return;

        if (!window.confirm(
            "Return to the previous question? Unsaved changes will be discarded."
        )) return;

        batchCurrent--;

        openQuestionForm(previous, true);

    });

    $("cancelQuestionButton").addEventListener("click", () => {

        if (managementBusy) return;

        $("questionFormSection").hidden = true;

        editingQuestionId = null;

        batchTotal = 0;
        batchCurrent = 0;
        batchExamId = null;

        form.reset();
    });

    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (managementBusy ||
            selectedExam?.status !== "draft") return;

        const button =
            event.submitter || $("saveNextButton");

        const saveAndExit =
            button.id === "saveExitButton";

        const examId = selectedExamId;
        const questionId = editingQuestionId;

        let openNext = false;

        const inBatch = batchTotal > 0 &&
            batchExamId === examId;

        const body = {

            question_text: $("questionText").value.trim(),

            option_a: $("optionA").value.trim(),

            option_b: $("optionB").value.trim(),

            option_c: $("optionC").value.trim(),

            option_d: $("optionD").value.trim(),

            correct_answer: $("correctAnswer").value,

            topic: $("questionTopic").value.trim() || null,

            difficulty: $("questionDifficulty").value || null,

            explanation:
                $("questionExplanation").value.trim() || null
        };

        if (!body.topic) delete body.topic;

        managementBusy = true;
        $("saveNextButton").disabled = true;
        $("saveExitButton").disabled = true;

        const originalLabel = button.textContent;
        button.textContent = "Saving question...";

        showMessage("questionFormMessage", "");

        try {

            if (questionId !== null) {

                await api(
                    `/instructor/exams/${examId}/questions/${questionId}`,
                    "PUT",
                    body
                );

            } else {

                await api(
                    `/instructor/exams/${examId}/questions`,
                    "POST",
                    body
                );
            }

            $("questionFormSection").hidden = true;

            editingQuestionId = null;

            form.reset();

            await loadExamDetails(examId);

            if (!saveAndExit && inBatch &&
                batchCurrent < batchTotal &&
                selectedExamId === examId &&
                selectedExam?.status === "draft") {

                batchCurrent++;
                openNext = true;

                showMessage(
                    "examManagementMessage",
                    `Question ${batchCurrent - 1} saved successfully.`
                );

            } else {

                batchTotal = 0;
                batchCurrent = 0;
                batchExamId = null;

                showMessage(
                    "examManagementMessage",
                    selectedExam?.required_questions != null &&
                    selectedExam.question_count === selectedExam.required_questions
                        ? "All questions completed. Your exam is ready for review."
                        : saveAndExit
                            ? "Progress saved. You can resume this exam later."
                            : "Question saved successfully."
                );
            }

        } catch (error) {

            handleError("questionFormMessage", error);

        } finally {

            button.textContent = originalLabel;
            $("saveNextButton").disabled = false;
            $("saveExitButton").disabled = false;
            managementBusy = false;

            if (!openNext && $("questionFormSection").hidden) {
                $("examManagementSection").scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });
            }

            if (openNext) {
                const nextQuestion =
                    selectedExam.required_questions != null
                        ? savedExamQuestions[batchCurrent - 1] || null
                        : null;

                openQuestionForm(nextQuestion, true);
            }
        }

    });
}


// ========================================
// Delete Question
// ========================================

async function deleteQuestion(questionId) {

    if (managementBusy ||
        selectedExam?.status !== "draft") return;

    if (!window.confirm("Delete this question?")) return;

    const examId = selectedExamId;

    managementBusy = true;

    try {

        await api(
            `/instructor/exams/${examId}/questions/${questionId}`,
            "DELETE"
        );

        await loadExamDetails(examId);

        showMessage(
            "examManagementMessage",
            "Question deleted successfully."
        );

    } catch (error) {

        handleError("examManagementMessage", error);

    } finally {

        managementBusy = false;
    }
}


// ========================================
// Publish and Close Exam
// ========================================

async function changeExamStatus(action) {

    if (managementBusy || !selectedExam) return;

    if (action === "publish" &&
        selectedExam.status !== "draft") return;

    if (action === "close" &&
        selectedExam.status !== "published") return;

    const confirmed = window.confirm(
        action === "publish"
            ? "Publish this exam? Questions cannot be edited after publishing."
            : "Close this exam? Students will no longer be able to take it."
    );

    if (!confirmed) return;

    const examId = selectedExamId;

    const button = action === "publish"
        ? $("publishExamButton")
        : $("closeExamButton");

    managementBusy = true;
    button.disabled = true;

    const originalLabel = button.textContent;

    button.textContent = action === "publish"
        ? "Publishing..."
        : "Closing...";

    showMessage("examManagementMessage", "");

    try {

        await api(
            `/instructor/exams/${examId}/${action}`,
            "POST"
        );

        await loadInstructorDashboard();

        await loadExamDetails(examId);

        showMessage(
            "examManagementMessage",
            action === "publish"
                ? "Exam published successfully."
                : "Exam closed successfully."
        );

    } catch (error) {

        handleError("examManagementMessage", error);

        button.disabled = false;

    } finally {

        button.textContent = originalLabel;
        managementBusy = false;
    }
}


// ========================================
// Exam Management Controls
// ========================================

function initializeExamManagement() {

    if (!$("examManagementSection")) return;

    $("closeExamDetails").addEventListener("click", () => {

        if (managementBusy) return;

        detailsRequest++;

        $("examManagementSection").hidden = true;
        $("questionFormSection").hidden = true;

        selectedExamId = null;
        selectedExam = null;
        editingQuestionId = null;

    });

    $("publishExamButton").addEventListener("click", () => {

        changeExamStatus("publish");

    });

    $("closeExamButton").addEventListener("click", () => {

        changeExamStatus("close");

    });
}


// ========================================
// Initialize Frontend
// ========================================

document.addEventListener("DOMContentLoaded", () => {

    initializeLogin();

    initializeLogout();

    loadProfile();

    loadInstructorDashboard();

    initializeCreateExam();

    initializeQuestionForm();

    initializeExamManagement();

});

// ========================================
// Create Exam Sidebar Navigation
// ========================================

document.addEventListener("DOMContentLoaded", () => {

    const navCreateExam =
        document.getElementById("navCreateExam");

    const createExamButton =
        document.getElementById("createExamButton");

    const createExamSection =
        document.getElementById("createExamSection");

    if (!navCreateExam ||
        !createExamButton ||
        !createExamSection) return;

    navCreateExam.addEventListener("click", (event) => {

        event.preventDefault();

        if (createExamSection.hidden) {
            createExamButton.click();
        }

        createExamSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    });

});
/* Login Password Visibility */

document.addEventListener("DOMContentLoaded", () => {
    const passwordInput = document.getElementById("password");
    const togglePassword = document.getElementById("togglePassword");

    if (!passwordInput || !togglePassword) {
        return;
    }

    togglePassword.addEventListener("click", () => {
        const isHidden = passwordInput.type === "password";

        passwordInput.type = isHidden ? "text" : "password";

        togglePassword.textContent = isHidden ? "Hide" : "Show";

        togglePassword.setAttribute(
            "aria-label",
            isHidden ? "Hide password" : "Show password"
        );

        togglePassword.setAttribute(
            "aria-pressed",
            String(isHidden)
        );
    });
});

// ========================================
// OES Active Sidebar Navigation
// ========================================

document.addEventListener("DOMContentLoaded", () => {

    const navLinks = document.querySelectorAll(
        ".oes-sidebar .sidebar-nav a.nav-link"
    );

    if (!navLinks.length) return;

    function setActiveLink(selectedLink) {

        navLinks.forEach(link => {

            link.classList.remove("active");
            link.removeAttribute("aria-current");

        });

        if (selectedLink) {

            selectedLink.classList.add("active");
            selectedLink.setAttribute(
                "aria-current",
                "location"
            );

        }
    }

    function updateActiveNavigation() {

        const currentHash = window.location.hash;

        const matchingLink = Array.from(navLinks).find(link => {

            const linkURL = new URL(
                link.href,
                window.location.origin
            );

            return (
                linkURL.pathname === window.location.pathname &&
                linkURL.hash === currentHash
            );

        });

        setActiveLink(matchingLink || navLinks[0]);
    }

    navLinks.forEach(link => {

        link.addEventListener("click", event => {

            if (
                link.classList.contains("disabled") ||
                link.getAttribute("aria-disabled") === "true"
            ) {
                return;
            }

            if (link.id === "navCreateExam") {

                const section = document.getElementById(
                    "createExamSection"
                );

                if (!section || section.hidden) return;
            }

            setActiveLink(link);

        });

    });

    window.addEventListener(
        "hashchange",
        updateActiveNavigation
    );

    updateActiveNavigation();

});
