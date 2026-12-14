"""OES assistant: restricted help topics and Gemini-backed phrasing."""
import os
import re
from .knowledge import TOPICS, REFUSAL

def select_topic(message, role):
    text = re.sub(r"[?.!]+$", "", message.lower().strip())
    text = " ".join(text.split())
    text = re.sub(r"^(please |can you tell me )", "", text)
    text = re.sub(r" please$", "", text)
    patterns = {
        "student": {
            "start": r"(how (do|can) i (start|take|begin) an exam|how to start an exam|where (do|can) i start (an|my) exam|how (do|can) i start my exam)",
            "submit": r"(how (do|can) i submit (an|my|the) exam|how to submit an exam)",
            "results": r"(how (do|can) i (view|see|check) my (results|grades|exam history)|how to view results|where (do|can) i (view|see|check) my (results|grades|exam history))",
        },
        "instructor": {
            "create": r"(how (do|can) i create an exam|how to create an exam|how (do|can) i make an exam|where (do|can) i create an exam)",
            "questions": r"(how (do|can) i (add|edit) questions|how to add questions)",
            "publish": r"(how (do|can) i (publish|close) an exam|how to publish an exam)",
            "results": r"(how (do|can) i (view results|export grades|view reports)|how to export grades|where (do|can) i (view results|export grades|view reports))",
        },
    }
    for topic, pattern in patterns.get(role, {}).items():
        if re.fullmatch(pattern, text):
            return TOPICS[role][topic]
    return None

def answer(message, role):
    fact = select_topic(message, role)
    if fact is None:
        return REFUSAL
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"],
                          http_options=types.HttpOptions(timeout=15000))
    response = client.models.generate_content(
        model=os.environ["GEMINI_MODEL"],
        contents=fact,
        config=types.GenerateContentConfig(
            system_instruction="You are OES AI Assistant. Restate only the supplied system help fact clearly and briefly. Do not add facts, answer exam questions, or claim access to records.",
            max_output_tokens=256,
            temperature=0.1,
        ),
    )
    return response.text.strip() if response.text else fact
