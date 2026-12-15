"""Deployment smoke test for the integrated ExamRush app (run against examrush_test only).
It creates and publishes one exam, submits as a student, and checks grading and reports.
Usage: python tests/deploy_smoke.py BASE_URL TEST_ACCOUNT_PASSWORD   (needs: pip install requests)
"""
import sys, time, requests

BASE, PW = sys.argv[1].rstrip("/"), sys.argv[2]
TITLE = f"E2E Deploy Check {int(time.time())}"  # the app rejects duplicate titles
results = []

def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail else ""))

class Session(requests.Session):
    """Keep COOKIE_SECURE=true in the app: over loopback HTTP only, send Secure cookies like browsers do."""
    def request(self, *args, **kwargs):
        r = super().request(*args, **kwargs)
        if BASE.startswith("http://127.0.0.1"):
            for cookie in self.cookies:
                cookie.secure = False
        return r

def client(email, role):
    s = Session()
    tok = s.get(f"{BASE}/csrf-token").json()["csrf_token"]
    s.headers["X-CSRFToken"] = tok
    r = s.post(f"{BASE}/login", json={"email": email, "password": PW, "role": role})
    # login clears the session, so fetch a fresh CSRF token (same as the frontend)
    s.headers["X-CSRFToken"] = s.get(f"{BASE}/csrf-token").json()["csrf_token"]
    return s, r

r = requests.get(f"{BASE}/portal/login")
check("portal login page loads", r.status_code == 200, r.status_code)

ins, r = client("instructor1@test.invalid", "instructor")
check("instructor login", r.status_code == 200, r.text[:80])
bad, r = client("instructor1@test.invalid", "student")
# Older builds reject the mismatched role; newer builds ignore it and detect the role from the account.
check("client cannot choose its role", r.status_code == 401 or r.json().get("role") == "instructor", r.status_code)

r = ins.post(f"{BASE}/instructor/exams", json={"title": TITLE, "duration_minutes": 10, "required_questions": 201})
check("question limit enforced", r.status_code == 400, r.text[:80])
r = ins.post(f"{BASE}/instructor/exams", json={"title": TITLE, "description": "two-VM test", "duration_minutes": 10, "required_questions": 3})
check("create exam", r.status_code == 201, r.text[:80])
exam_id = r.json().get("exam_id")
r = ins.post(f"{BASE}/instructor/exams/{exam_id}/publish")
check("incomplete exam cannot be published", 400 <= r.status_code < 500, r.status_code)
qids = []
for i, correct in enumerate(["A", "B", "C"]):
    r = ins.post(f"{BASE}/instructor/exams/{exam_id}/questions", json={
        "question_text": f"Q{i+1}?", "option_a": "a", "option_b": "b", "option_c": "c", "option_d": "d",
        "correct_answer": correct, "topic": "deploy", "difficulty": "easy", "explanation": "x"})
    check(f"add question {i+1}", r.status_code in (200, 201), r.text[:80])
    qids.append(r.json().get("question_id"))
r = ins.post(f"{BASE}/instructor/exams/{exam_id}/publish")
check("publish exam", r.status_code == 200, r.text[:80])

stu, r = client("student1@test.invalid", "student")
check("student login", r.status_code == 200, r.text[:80])
r = stu.get(f"{BASE}/student/exams")
check("student sees exam", r.status_code == 200 and str(exam_id) in r.text, r.status_code)
r = stu.post(f"{BASE}/student/exams/{exam_id}/start")
check("start attempt", r.status_code in (200, 201), r.text[:80])
r = stu.get(f"{BASE}/student/exams/{exam_id}/questions")
check("get questions", r.status_code == 200 and "correct_answer" not in r.text, "answer key hidden")
qs = r.json().get("questions", [])
ids = [q.get("question_id") for q in qs]
key = dict(zip(qids, ["A", "B", "C"]))
answers = {str(q): (key.get(q) if q != ids[-1] else "D") for q in ids}  # 2 of 3 right
r = stu.post(f"{BASE}/student/exams/{exam_id}/submit", json={"answers": answers})
check("submit exam", r.status_code in (200, 201), r.text[:120])
body = r.json()
check("auto grading 2/3", body.get("score") == 2, body)
r = stu.post(f"{BASE}/student/exams/{exam_id}/submit", json={"answers": answers})
check("double submit blocked", r.status_code >= 400, r.status_code)
r = stu.get(f"{BASE}/student/results")
check("student results", r.status_code == 200 and TITLE in r.text, r.status_code)
r = stu.get(f"{BASE}/instructor/exams")
check("student blocked from instructor API", r.status_code in (401, 403), r.status_code)

for path in ["submissions", "analytics", "performance", "export"]:
    r = ins.get(f"{BASE}/instructor/exams/{exam_id}/{path}")
    check(f"instructor report: {path}", r.status_code == 200, r.status_code)
r = ins.get(f"{BASE}/instructor/results")
check("instructor results", r.status_code == 200, r.status_code)

r = stu.post(f"{BASE}/api/chatbot", json={"message": "how do I start an exam?"})
check("chatbot answers or reports provider unavailable", r.status_code in (200, 503), r.status_code)

print(f"\nEXAM_ID={exam_id}")
print(f"{sum(ok for _, ok in results)}/{len(results)} checks passed")
sys.exit(0 if all(ok for _, ok in results) else 1)
