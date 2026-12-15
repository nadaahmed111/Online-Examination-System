"""Role-specific, allowlisted help topics for OES."""
TOPICS = {
    "student": {
        "start": "Open your student dashboard, select an available published exam and start it.",
        "submit": "Select your answers and submit the exam before the timer expires.",
        "results": "Open your results or exam history to view your own grades.",
    },
    "instructor": {
        "create": "Open your instructor dashboard and create an exam with a title and duration.",
        "questions": "Open your draft exam and add or edit its multiple-choice questions.",
        "publish": "Publish the exam when its questions are ready. Close it when appropriate.",
        "results": "Open the exam results or reports to review submissions and export grades.",
    },
}
REFUSAL = "I can only help with using OES. I cannot answer exam questions or access private records."
