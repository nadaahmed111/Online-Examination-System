// ========================================
// ExamRush Frontend API Integration
// ========================================

let csrfToken;


// ========================================
// CSRF Protection
// ========================================

async function refreshCsrf() {

    const response = await fetch("/csrf-token", {
        credentials: "same-origin",
        cache: "no-store"
    });

    if (!response.ok) {
        throw new Error("Unable to obtain CSRF token.");
    }

    const data = await response.json();

    csrfToken = data.csrf_token;
}


// ========================================
// Reusable API Request Function
// ========================================

async function api(path, method = "GET", body) {

    const headers = {};

    method = method.toUpperCase();

    if (["POST", "PUT", "DELETE"].includes(method)) {

        if (!csrfToken) {
            await refreshCsrf();
        }

        headers["X-CSRFToken"] = csrfToken;
    }

    if (body !== undefined) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(path, {

        method,
        headers,
        credentials: "same-origin",

        ...(body !== undefined
            ? { body: JSON.stringify(body) }
            : {})

    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {

        const error = new Error(
            data.error || `HTTP ${response.status}`
        );

        error.status = response.status;
        error.details = data;

        if (
            response.status === 400 &&
            data.error === "CSRF validation failed"
        ) {
            csrfToken = undefined;
        }

        throw error;
    }

    return data;
}


// ========================================
// Login Function
// ========================================

async function login(email, password, role) {

    await refreshCsrf();

    const user = await api("/login", "POST", {
        email,
        password,
        role
    });

    csrfToken = undefined;

    await refreshCsrf();

    return user;
}


// ========================================
// Logout Function
// ========================================

async function logout() {

    await api("/logout", "POST");

    csrfToken = undefined;

    await refreshCsrf();
}


// ========================================
// Login Form Integration
// ========================================

document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("loginForm");

    if (!form) return;

    const button = document.getElementById("loginButton");
    const message = document.getElementById("loginMessage");

    form.addEventListener("submit", async (event) => {

        event.preventDefault();

        const email = document
            .getElementById("email")
            .value.trim();

        const password = document
            .getElementById("password")
            .value;

        const role = document
            .getElementById("role")
            .value;

        button.disabled = true;
        button.textContent = "Signing in...";

        message.hidden = true;

        try {

            const user = await login(
                email,
                password,
                role
            );

            if (user.role === "instructor") {

                window.location.href = "/portal/instructor";

            } else if (user.role === "student") {

                window.location.href = "/portal/student";

            } else {

                throw new Error("Invalid user role.");
            }

        } catch (error) {

            message.textContent = error.message;
            message.style.color = "red";
            message.hidden = false;

        } finally {

            button.disabled = false;
            button.textContent = "Sign In";
        }

    });

    // Enable login only after the handler is registered.
    button.disabled = false;

});


// ========================================
// Logout Button Integration
// ========================================

document.addEventListener("DOMContentLoaded", () => {

    const button = document.getElementById("logoutButton");
    const message = document.getElementById("logoutMessage");

    if (!button) return;

    button.addEventListener("click", async () => {

        button.disabled = true;
        button.textContent = "Logging out...";

        message.hidden = true;

        try {

            await logout();

            window.location.replace("/portal/login");

        } catch (error) {

            if (error.status === 401) {

                window.location.replace("/portal/login");
                return;

            }

            message.textContent = error.message;
            message.hidden = false;

            button.disabled = false;
            button.textContent = "Log Out";

        }

    });

});




// ========================================
// Instructor Dashboard
// ========================================

async function loadInstructorDashboard() {

    const tableBody =
        document.getElementById("recentExamsBody");

    if (!tableBody) return;

    const message =
        document.getElementById("dashboardMessage");

    try {

        const [exams, results] = await Promise.all([
            api("/instructor/exams"),
            api("/instructor/results")
        ]);

        document.getElementById("totalExams")
            .textContent = exams.length;

        document.getElementById("publishedExams")
            .textContent = exams.filter(
                exam => exam.status.toLowerCase() === "published"
            ).length;

        const uniqueStudents = new Set(
            results.map(result => result.student_id)
        );

        document.getElementById("totalStudents")
            .textContent = uniqueStudents.size;

        document.getElementById("totalSubmissions")
            .textContent = results.length;

        tableBody.replaceChildren();

        if (exams.length === 0) {

            const row = tableBody.insertRow();
            const cell = row.insertCell();

            cell.colSpan = 3;
            cell.textContent = "No exams available.";

        } else {

            exams.slice(0, 5).forEach(exam => {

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

                if (status === "published") {
                    badge.classList.add("status-published");
                } else if (status === "draft") {
                    badge.classList.add("status-draft");
                }

                badge.textContent =
                    status.charAt(0).toUpperCase() +
                    status.slice(1);

                statusCell.appendChild(badge);

            });

        }

        message.textContent = "";

    } catch (error) {

        if (error.status === 401) {
            window.location.href = "/portal/login";
            return;
        }

        message.textContent =
            "Unable to load dashboard: " + error.message;

    }

}

document.addEventListener(
    "DOMContentLoaded",
    loadInstructorDashboard
);
