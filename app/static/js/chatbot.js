// ========================================
// OES AI Chatbot
// ========================================

document.addEventListener("DOMContentLoaded", () => {

    const chatbot = document.getElementById("examrushChatbot");

    if (!chatbot) return;

    // Development mode:
    // Change to false when the backend is ready.

    const MOCK_MODE = false;

    const toggle = document.getElementById("chatbotToggle");
    const chatWindow = document.getElementById("chatbotWindow");
    const close = document.getElementById("chatbotClose");
    const clear = document.getElementById("chatbotClear");
    const messages = document.getElementById("chatbotMessages");
    const suggestions = document.getElementById("chatbotSuggestionList");
    const typing = document.getElementById("chatbotTyping");
    const errorMessage = document.getElementById("chatbotError");
    const form = document.getElementById("chatbotForm");
    const input = document.getElementById("chatbotInput");
    const send = document.getElementById("chatbotSend");

    let busy = false;
    let conversationVersion = 0;

    // Role used for UI suggestions only.
    // Backend authorization uses the session.

    const role = window.location.pathname === "/portal/instructor"
        ? "instructor"
        : "student";


    // ========================================
    // Role-Specific Suggested Questions
    // ========================================

    const suggestedQuestions = {

        student: [
            "How can I start an exam?",
            "Where can I view my results?",
            "How can I check my exam history?",
            "How do I submit an exam?"
        ],

        instructor: [
            "How can I create an exam?",
            "How can I add questions?",
            "How can I publish an exam?",
            "How can I view results?",
            "How can I export grades?"
        ]
    };


    // ========================================
    // Mock Responses
    // ========================================

    const mockResponses = {

        student: {

            "How can I start an exam?":
                "Go to Available Exams on your student dashboard. Select Start Exam next to the examination you want to take.",

            "Where can I view my results?":
                "Open the My Results section of your student dashboard to view your examination scores.",

            "How can I check my exam history?":
                "Select Exam History from your student dashboard to review your previous examination attempts.",

            "How do I submit an exam?":
                "Select your answers and click Submit Exam before the examination deadline. Confirm your submission when prompted."
        },

        instructor: {

            "How can I create an exam?":
                "Open your instructor dashboard and select Create Exam. Enter the title, description and duration, then save the exam.",

            "How can I add questions?":
                "Open a draft exam using Manage. Select Add Question, enter the question and answer options, choose the correct answer and save.",

            "How can I publish an exam?":
                "Open a draft exam, add at least one question and select Publish Exam. Confirm the action to make it available to students.",

            "How can I view results?":
                "Open the Grades section of your instructor dashboard and select an exam to view its student submissions.",

            "How can I export grades?":
                "Open the Grades section, select an exam and click the CSV export button to download the available grades."
        }
    };


    // ========================================
    // Open and Close Chatbot
    // ========================================

    function setChatOpen(isOpen) {

        chatWindow.hidden = !isOpen;

        toggle.setAttribute(
            "aria-expanded",
            String(isOpen)
        );

        toggle.setAttribute(
            "aria-label",
            isOpen
                ? "Close OES assistant"
                : "Open OES assistant"
        );

        if (isOpen) {

            scrollToBottom();
            input.focus();

        } else {

            toggle.focus();
        }
    }

    toggle.addEventListener("click", () => {

        setChatOpen(chatWindow.hidden);
    });

    close.addEventListener("click", () => {

        setChatOpen(false);
    });

    document.addEventListener("keydown", event => {

        if (
            event.key === "Escape" &&
            !chatWindow.hidden
        ) {

            setChatOpen(false);
        }
    });


    // ========================================
    // Conversation Messages
    // ========================================

    function addMessage(text, sender) {

        const message = document.createElement("div");

        message.className =
            `chatbot-message ${sender}`;

        const bubble = document.createElement("div");

        bubble.className = "chatbot-bubble";

        // textContent prevents messages from
        // being interpreted as executable HTML.

        bubble.textContent = text;

        message.appendChild(bubble);

        messages.appendChild(message);

        scrollToBottom();

        return message;
    }


    function scrollToBottom() {

        messages.scrollTop =
            messages.scrollHeight;
    }


    // ========================================
    // Suggested Question Buttons
    // ========================================

    function renderSuggestions() {

        suggestions.replaceChildren();

        suggestedQuestions[role].forEach(question => {

            const button = document.createElement("button");

            button.type = "button";

            button.className = "chatbot-suggestion";

            button.textContent = question;

            button.disabled = busy;

            button.addEventListener("click", () => {

                sendMessage(question);
            });

            suggestions.appendChild(button);
        });
    }


    // ========================================
    // Loading State
    // ========================================

    function setBusy(value) {

        busy = value;

        typing.hidden = !value;

        send.disabled = value;

        send.textContent = value
            ? "Sending..."
            : "Send";

        input.disabled = value;

        suggestions.querySelectorAll("button")
            .forEach(button => {

                button.disabled = value;
            });

        scrollToBottom();
    }


    // ========================================
    // Error Handling
    // ========================================

    function showError(text = "") {

        errorMessage.textContent = text;

        errorMessage.hidden = !text;
    }


    // ========================================
    // Mock Assistant
    // ========================================

    async function getMockResponse(message) {

        // Simulate an AI response delay.

        await new Promise(resolve => {

            setTimeout(resolve, 900);
        });

        const normalized =
            message.trim().toLowerCase();

        const match = Object.entries(
            mockResponses[role]
        ).find(([question]) =>

            question.toLowerCase() === normalized
        );

        if (match) {

            return match[1];
        }

        return (
            "I can help you navigate the Online Examination System and " +
            "understand its features. I cannot provide " +
            "exam answers, confidential information " +
            "or assistance with unrelated topics. " +
            "Please try one of the suggested questions."
        );
    }


    // ========================================
    // Backend API Integration
    // ========================================

    async function getAssistantResponse(message) {

        if (MOCK_MODE) {

            return await getMockResponse(message);
        }

        // Reuse the existing API helper in main.js.
        // It handles session cookies and CSRF tokens.

        const result = await api(
            "/api/chatbot",
            "POST",
            { message }
        );

        if (
            result.success !== true ||
            typeof result.response !== "string" ||
            !result.response.trim()
        ) {

            throw new Error(
                "The assistant is temporarily unavailable."
            );
        }

        return result.response;
    }


    // ========================================
    // Send Message
    // ========================================

    async function sendMessage(message) {

        const text = message.trim();

        if (!text || busy) return;

        if (text.length > 500) {

            showError(
                "Please keep your message at 500 characters or fewer."
            );

            return;
        }

        const requestVersion = conversationVersion;

        showError();

        const userMessage = addMessage(text, "user");

        input.value = "";

        setBusy(true);

        try {

            const response =
                await getAssistantResponse(text);

            if (requestVersion !== conversationVersion) {
                return;
            }

            addMessage(response, "assistant");

        } catch (error) {

            if (requestVersion !== conversationVersion) {
                return;
            }

            if (error.status === 401) {

                window.location.replace("/portal/login");

                return;
            }

            userMessage.remove();

            input.value = text;

            showError(
                "The assistant is temporarily unavailable. " +
                "Your message has been restored. "
                + "Please try sending it again later."
            );

        } finally {

            if (requestVersion === conversationVersion) {

                setBusy(false);

                if (!chatWindow.hidden) {

                    input.focus();
                }
            }
        }
    }


    // ========================================
    // Message Form
    // ========================================

    form.addEventListener("submit", event => {

        event.preventDefault();

        sendMessage(input.value);
    });


    // ========================================
    // Clear Conversation
    // ========================================

    clear.addEventListener("click", () => {

        conversationVersion++;

        messages.replaceChildren();

        input.value = "";

        showError();

        setBusy(false);

        addMessage(
            "Hi! I'm your OES assistant. " +
            "I can help you navigate the platform " +
            "and understand its features. " +
            "How can I help you today?",
            "assistant"
        );

        renderSuggestions();

        input.focus();
    });


    // ========================================
    // Initialize Chatbot
    // ========================================

    renderSuggestions();

});