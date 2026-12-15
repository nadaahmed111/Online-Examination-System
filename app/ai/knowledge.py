"""Role-specific, allowlisted help topics for OES."""

TOPICS = {
    "student": {
        "start": (
            "Open your student dashboard, select an available "
            "published exam and start it. If you have an active "
            "attempt, resume it when available."
        ),
        "submit": (
            "Select your answers and submit the exam before "
            "the timer expires."
        ),
        "results": (
            "Open your results or exam history to view "
            "your own grades."
        ),
    },
    "instructor": {
        "create": (
            "Open your instructor dashboard and create a new exam. "
            "Enter the title, duration and required number of "
            "questions. Continue to the question editor."
        ),
        "questions": (
            "Open your draft exam and enter each multiple-choice "
            "question, its options and the correct answer. "
            "Use Save & Next to save the current question and "
            "continue. Use Previous to review earlier questions. "
            "Use Save & Exit to save your progress and return later. "
            "You can resume an unfinished draft from your dashboard."
        ),
        "publish": (
            "Complete the required number of questions before "
            "publishing the exam. Review your questions and "
            "publish the exam when ready. Close it when appropriate."
        ),
        "results": (
            "Open the exam results or reports to review "
            "submissions, view performance analytics and "
            "export grades."
        ),
    },
}

REFUSAL = (
    "I can only help with using OES. "
    "I cannot answer exam questions or access private records."
)
