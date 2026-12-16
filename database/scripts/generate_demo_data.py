import json
import urllib.request
import http.cookiejar
from getpass import getpass

BASE_URL = "http://127.0.0.1:8092"

# Question format: text, correct answer, three incorrect answers
EXAMS = [
    (1, "Demo - Cloud Computing Midterm", "published", [
        ("What does IaaS provide?", "Virtual infrastructure", "Email only", "Source code only", "Web design"),
        ("What is Docker used for?", "Containerization", "Image editing", "Routing cables", "Word processing"),
        ("What manages Kubernetes workloads?", "Control plane", "Web browser", "Text editor", "SQL client"),
        ("What is horizontal scaling?", "Adding more instances", "Increasing disk size", "Deleting backups", "Changing passwords"),
        ("What preserves container data?", "Volume", "Temporary layer", "CPU cache", "Container name"),
        ("What does SaaS provide?", "Ready-to-use software", "Physical cables", "Raw processors", "Only storage"),
        ("What is a hypervisor?", "Virtual machine manager", "Database table", "Firewall rule", "Programming language"),
        ("What distributes incoming traffic?", "Load balancer", "Text editor", "Compiler", "File extension"),
        ("What is fault tolerance?", "Continuing despite failures", "Removing authentication", "Stopping all services", "Deleting logs"),
        ("What describes a container template?", "Image", "Session", "Password", "IP address"),
    ]),
    (1, "Demo - Database Management Quiz", "closed", [
        ("What uniquely identifies a row?", "Primary key", "View", "Comment", "Default value"),
        ("Which command retrieves records?", "SELECT", "DROP", "DELETE", "ALTER"),
        ("What connects related tables?", "Foreign key", "Password", "Database name", "File extension"),
        ("What reduces data redundancy?", "Normalization", "Duplication", "Encryption", "Sorting"),
        ("Which clause filters rows?", "WHERE", "ORDER BY", "SELECT", "FROM"),
        ("Which function counts rows?", "COUNT", "LOWER", "ROUND", "TRIM"),
        ("What makes a transaction permanent?", "COMMIT", "ROLLBACK", "SELECT", "WHERE"),
        ("What improves lookup performance?", "Index", "Comment", "Duplicate row", "Null value"),
        ("Which join returns matching rows?", "INNER JOIN", "CROSS JOIN", "FULL JOIN", "LEFT JOIN"),
        ("What does ACID atomicity mean?", "All or nothing", "Unlimited storage", "Automatic sorting", "Public access"),
    ]),
    (1, "Demo - Computer Networks Quiz", "draft", [
        ("What translates domain names?", "DNS", "FTP", "ARP", "SSH"),
        ("Which protocol provides reliable delivery?", "TCP", "UDP", "ARP", "ICMP"),
        ("Which device routes between networks?", "Router", "Keyboard", "Monitor", "Repeater"),
        ("What identifies a network interface locally?", "MAC address", "URL", "File name", "Password"),
        ("What automatically assigns IP addresses?", "DHCP", "HTTP", "SMTP", "FTP"),
        ("Which protocol secures web traffic?", "HTTPS", "HTTP", "Telnet", "TFTP"),
        ("Which OSI layer handles routing?", "Network", "Physical", "Session", "Presentation"),
        ("What is a LAN?", "Local area network", "Large application node", "Logical access name", "Long antenna network"),
        ("What measures transmission delay?", "Latency", "Storage", "Resolution", "Voltage"),
        ("Which device forwards Ethernet frames?", "Switch", "Printer", "Scanner", "Microphone"),
    ]),
    (2, "Demo - Machine Learning Midterm", "published", [
        ("Which task predicts categories?", "Classification", "Regression", "Sorting", "Encryption"),
        ("Which task predicts continuous values?", "Regression", "Classification", "Hashing", "Routing"),
        ("What is overfitting?", "Learning training noise", "Removing all features", "Collecting more data", "Reducing storage"),
        ("Which data evaluates final generalization?", "Test set", "Training labels", "Model weights", "Feature names"),
        ("Which algorithm uses nearby examples?", "KNN", "PCA", "SQL", "DNS"),
        ("What is supervised learning based on?", "Labeled examples", "No observations", "Network addresses", "Random passwords"),
        ("Which metric measures correct predictions overall?", "Accuracy", "Latency", "Bandwidth", "Storage"),
        ("What does feature scaling adjust?", "Numerical feature ranges", "Class names", "File extensions", "User roles"),
        ("What can detect groups in unlabeled data?", "Clustering", "Regression only", "Authentication", "Compilation"),
        ("What helps estimate model generalization?", "Cross-validation", "Data duplication", "Removing test data", "Changing filenames"),
    ]),
    (2, "Demo - Cyber Security Assessment", "closed", [
        ("What protects data confidentiality?", "Encryption", "Compression", "Sorting", "Caching"),
        ("What is phishing?", "Deceptive communication", "Database indexing", "File compression", "Network routing"),
        ("What adds another authentication factor?", "MFA", "HTTP", "DNS", "FTP"),
        ("What should store passwords securely?", "Salted password hashes", "Plain text", "Public files", "URL parameters"),
        ("What limits unnecessary access?", "Least privilege", "Public permissions", "Shared passwords", "Anonymous access"),
        ("What helps prevent SQL injection?", "Parameterized queries", "String concatenation", "Disabling logs", "Removing passwords"),
        ("What filters network traffic?", "Firewall", "Compiler", "Spreadsheet", "Monitor"),
        ("What helps recover lost data?", "Backups", "Cookies", "Comments", "Temporary files"),
        ("What does integrity protect?", "Data accuracy", "Internet speed", "Screen size", "Battery life"),
        ("What fixes known software vulnerabilities?", "Security patches", "File renaming", "Deleting documentation", "Changing wallpaper"),
    ]),
    (2, "Demo - Internet of Things Quiz", "draft", [
        ("What measures environmental conditions?", "Sensor", "Actuator", "Display", "Battery"),
        ("What produces physical movement?", "Actuator", "Database", "Router", "Sensor"),
        ("Which protocol supports publish-subscribe?", "MQTT", "FTP", "SMTP", "ARP"),
        ("Which technology supports short-range communication?", "Bluetooth", "HDMI", "SQL", "USB storage"),
        ("What processes data near its source?", "Edge computing", "Remote printing", "File sorting", "Manual logging"),
        ("Which component controls embedded devices?", "Microcontroller", "Keyboard", "Monitor", "Hard disk"),
        ("What measures temperature?", "Temperature sensor", "Servo motor", "Relay", "LED"),
        ("What connects devices to a wider network?", "Gateway", "Resistor", "Switch button", "Battery"),
        ("Which technology supports low-power mesh networks?", "Zigbee", "HDMI", "VGA", "SATA"),
        ("What is IoT automation?", "Automatic actions based on conditions", "Manual typing", "Printing reports", "Deleting sensor data"),
    ]),
]


class API:
    def __init__(self, email, password, role):
        cookies = http.cookiejar.CookieJar()
        self.client = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(cookies)
        )
        self.token = self.call("/csrf-token")["csrf_token"]
        result = self.call("/login", "POST", {
            "email": email,
            "password": password
        })
        assert result["role"] == role
        self.token = self.call("/csrf-token")["csrf_token"]
        print("Login PASS:", email)

    def call(self, path, method="GET", data=None):
        headers = {"Accept": "application/json"}
        body = None

        if method != "GET":
            headers["X-CSRFToken"] = self.token

        if data is not None:
            headers["Content-Type"] = "application/json"
            body = json.dumps(data).encode()

        request = urllib.request.Request(
            BASE_URL + path,
            data=body,
            headers=headers,
            method=method
        )

        try:
            with self.client.open(request, timeout=30) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as error:
            raise RuntimeError(
                f"{method} {path}: HTTP {error.code}"
            ) from error


def main():
    print("Local demo data generation")
    print("Target:", BASE_URL)

    if input("Type LOCAL-DEMO to continue: ") != "LOCAL-DEMO":
        return

    password = getpass("Demo accounts password: ")

    instructors = {
        i: API(f"instructor{i}@test.invalid", password, "instructor")
        for i in (1, 2)
    }

    students = {
        i: API(f"student{i}@test.invalid", password, "student")
        for i in (1, 2)
    }

    del password

    # Check for duplicate demo titles before making changes.
    titles = {exam[1] for exam in EXAMS}

    for api in instructors.values():
        existing = api.call("/instructor/exams")
        if any(exam["title"] in titles for exam in existing):
            raise RuntimeError(
                "Demo exams already exist. Stop and review."
            )

    created = []

    for owner, title, status, questions in EXAMS:
        api = instructors[owner]

        exam = api.call("/instructor/exams", "POST", {
            "title": title,
            "description": "University discussion demo assessment.",
            "duration_minutes": 30,
            "required_questions": len(questions)
        })

        exam_id = exam["exam_id"]
        path = f"/instructor/exams/{exam_id}"
        answer_key = {}

        for index, question in enumerate(questions):
            text, correct, *wrong = question
            options = [correct] + wrong

            # Vary the position of the correct answer.
            shift = index % 4
            options = options[shift:] + options[:shift]
            letter = "ABCD"[options.index(correct)]

            result = api.call(path + "/questions", "POST", {
                "question_text": text,
                "option_a": options[0],
                "option_b": options[1],
                "option_c": options[2],
                "option_d": options[3],
                "correct_answer": letter,
                "topic": title.split(" - ")[1],
                "difficulty": "medium",
                "explanation": correct
            })

            answer_key[result["question_id"]] = letter

        detail = api.call(path)
        assert detail["question_count"] == 10

        if status != "draft":
            api.call(path + "/publish", "POST")

        if status == "closed":
            scores = (9, 4) if owner == 1 else (6, 8)

            for student_number, target in enumerate(scores, 1):
                student = students[student_number]
                student_path = f"/student/exams/{exam_id}"

                student.call(student_path + "/start", "POST")
                exam_questions = student.call(
                    student_path + "/questions"
                )["questions"]

                answers = {}

                for index, question in enumerate(exam_questions):
                    qid = question["question_id"]
                    correct = answer_key[qid]

                    if index < target:
                        selected = correct
                    else:
                        selected = next(
                            x for x in "ABCD" if x != correct
                        )

                    answers[str(qid)] = selected

                result = student.call(
                    student_path + "/submit",
                    "POST",
                    {"answers": answers}
                )

                assert result["score"] == target
                assert result["total_questions"] == 10

                print(
                    f"Student {student_number}: "
                    f"{title}: {result['score']}/10 PASS"
                )

            api.call(path + "/close", "POST")

            analytics = api.call(path + "/analytics")
            assert analytics["total_submissions"] == 2
            assert analytics["average_grade"] == sum(scores) * 5
            assert analytics["pass_rate"] == (
                sum(score >= 5 for score in scores) * 50
            )

            print("Analytics PASS:", analytics)

        assert api.call(path)["status"] == status

        created.append((exam_id, title, status))
        print("Exam PASS:", exam_id, title, status)

    for number, student in students.items():
        available = student.call("/student/exams")
        results = student.call("/student/results")
        history = student.call("/student/history")

        published_ids = {
            eid for eid, _, status in created
            if status == "published"
        }

        closed_ids = {
            eid for eid, _, status in created
            if status == "closed"
        }

        assert published_ids.issubset(
            {exam["exam_id"] for exam in available}
        )

        assert closed_ids.issubset({
            item["exam_id"] for item in history
            if item["status"] == "submitted"
        })

        assert len(results) >= 2

        print(f"Student {number}: available exams, results and history PASS")

    for api in list(instructors.values()) + list(students.values()):
        api.call("/logout", "POST")

    print("\nDEMO DATA GENERATION COMPLETED")
    print("6 exams, 60 questions, 4 completed submissions")
    print("All demo workflow checks passed.")


if __name__ == "__main__":
    main()
