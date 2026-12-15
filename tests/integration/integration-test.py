#!/usr/bin/env python3

import argparse
import json
import sys
import time
from urllib.request import urlopen
from urllib.error import URLError, HTTPError


def check(condition, message, error_message=None):
    if not condition:
        raise RuntimeError(error_message or message)

    print(f"[PASS] {message}")


def main():
    parser = argparse.ArgumentParser(
        description="ExamRush Integration Testing"
    )

    parser.add_argument("url")
    parser.add_argument("deployment")
    parser.add_argument("--students", type=int, required=True)
    parser.add_argument("--exams", type=int, required=True)
    parser.add_argument("--questions", type=int, required=True)

    args = parser.parse_args()

    base_url = args.url.rstrip("/")

    print("=" * 50)
    print("ExamRush - Integration Testing")
    print("=" * 50)
    print(f"Deployment: {args.deployment}")
    print(f"Application URL: {base_url}")
    print()

    try:
        start = time.perf_counter()

        with urlopen(base_url + "/", timeout=10) as response:
            status = response.status
            data = json.load(response)

        elapsed = (time.perf_counter() - start) * 1000

        check(status == 200, "HTTP status is 200")

        check(
            data.get("application") == "ExamRush",
            "Application name is correct"
        )

        check(
            data.get("status") == "Running",
            "Application is running"
        )

        check(
            data.get("database") == "Connected",
            "Database is connected"
        )

        check(
            data.get("students") == args.students,
            "Student count is correct",
            f"Student count mismatch: expected {args.students}, actual {data.get('students')}"
        )

        check(
            data.get("exams") == args.exams,
            "Exam count is correct",
            f"Exam count mismatch: expected {args.exams}, actual {data.get('exams')}"
      )
        check(
            data.get("questions") == args.questions,
            "Question count is correct",
            f"Question count mismatch: expected {args.questions}, actual {data.get('questions')}"
        )

        print()
        print(f"Response time: {elapsed:.2f} ms")
        print("Actual application response:")
        print(json.dumps(data, indent=4))
        print()
        print("Connectivity integration result: PASS")

        return 0

    except (HTTPError, URLError, TimeoutError,
            ValueError, RuntimeError, AttributeError) as error:

        print(f"[FAIL] {error}")
        print("Connectivity integration result: FAIL")

        return 1


if __name__ == "__main__":
    sys.exit(main())
