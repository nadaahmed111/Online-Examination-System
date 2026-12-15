# OES AI Assistant

The assistant provides role-specific guidance for students and instructors in English and Arabic. It is integrated into Flask and uses Gemini through an external API. No separate VM or database is required.

## How it works
1. Authenticate the user and validate the CSRF token.
2. Validate the message and apply a basic rate limit.
3. Match the question against approved role-specific help topics.
4. Reject unsupported questions locally.
5. Send only the approved help instruction, role and language to Gemini for phrasing.

## Configuration
Set GEMINI_API_KEY and GEMINI_MODEL as backend environment variables. Never commit or expose the key. The model used successfully during manual testing was gemini-3.5-flash-lite.

## API
POST /api/chatbot with JSON {"message":"How can I start an exam?"} and the current session and X-CSRFToken header.
Success: {"success":true,"response":"..."}.
Errors include 400, 401, 403, 429 and 503. The existing CSRF handler returns its own error format.

## Testing
From the repository root, install app/requirements.txt in a virtual environment and run:
```bash
python -m unittest discover -s tests -p "test_chatbot*.py" -v
```
The initial 14 logic tests and 7 endpoint tests passed on the Ubuntu VM. Manual checks after prompt improvement demonstrated English and Arabic responses, instructor guidance, student role rejection and unrelated-question rejection. The user reported completing the final regression run; retain its output as evidence.

## Limitations
Question matching uses a finite allowlist of English and Arabic phrases, not unrestricted natural-language understanding. Gemini output can vary. Rate limiting is 10 requests per 60 seconds per user per worker, not a distributed quota. The assistant does not access exam records or answer keys. Full browser integration and deployment testing remain pending.
