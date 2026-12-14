"""OES assistant: restricted help topics and Gemini-backed phrasing."""
import os
import re
from .knowledge import TOPICS, REFUSAL

ARABIC_TOPICS = {
    "student": {
        "start": ["ازاي ابدا الامتحان", "كيف ابدا الامتحان", "ازاي ادخل الامتحان"],
        "submit": ["ازاي اسلم الامتحان", "كيف اسلم الامتحان"],
        "results": ["ازاي اشوف نتيجة الامتحان", "ازاي اشوف درجاتي", "كيف اعرف نتيجتي"],
    },
    "instructor": {
        "create": ["ازاي اعمل امتحان", "كيف انشئ امتحان", "ازاي انشئ امتحان"],
        "questions": ["ازاي اضيف اسئلة", "كيف اضيف اسئلة"],
        "publish": ["ازاي انشر الامتحان", "كيف انشر الامتحان", "ازاي اقفل الامتحان"],
        "results": ["ازاي اشوف النتائج", "كيف اعرض النتائج", "ازاي اصدر الدرجات"],
    },
}

def is_arabic(message):
    return bool(re.search(r"[\u0621-\u064a]", message))

def normalize_arabic(message):
    message = re.sub(r"[\u064b-\u065f\u0640]", "", message)
    message = message.translate(str.maketrans("أإآى", "اااي"))
    return " ".join(message.strip().rstrip("؟?! .").split())

def select_topic(message, role):
    if is_arabic(message):
        normalized = normalize_arabic(message)
        for topic, phrases in ARABIC_TOPICS.get(role, {}).items():
            if normalized in phrases:
                return TOPICS[role][topic]
        return None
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
        return ("أقدر أساعدك في استخدام نظام OES فقط، ولا يمكنني الإجابة عن أسئلة الامتحانات أو الوصول إلى بيانات خاصة."
                if is_arabic(message) else REFUSAL)
    language = "Arabic" if is_arabic(message) else "English"
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"],
                          http_options=types.HttpOptions(timeout=15000))
    response = client.models.generate_content(
        model=os.environ["GEMINI_MODEL"],
        contents=f"Rewrite this approved OES help instruction as a direct answer to a {role} in {language}:\n{fact}",
        config=types.GenerateContentConfig(
            system_instruction=f"You are a user guide for OES. Reply in {language} with the supplied navigation instructions, addressing the user directly. Explain how the user can perform the steps; do not perform them yourself. Do not introduce yourself, add disclaimers, invent steps, or answer exam questions.",
            max_output_tokens=256,
            temperature=0.1,
        ),
    )
    if not response.text:
        raise RuntimeError("Empty assistant response")
    return response.text.strip()
