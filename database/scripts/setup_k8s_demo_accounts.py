import os
import psycopg
from werkzeug.security import generate_password_hash

if os.getenv("ALLOW_TEST_ACCOUNTS") != "true":
    raise RuntimeError("Test account creation is disabled")

if os.environ["DB_NAME"] != "examrush_db":
    raise RuntimeError("Expected Kubernetes demo database")

if os.getenv("ALLOW_K8S_DEMO_ACCOUNTS") != "true":
    raise RuntimeError("Kubernetes demo provisioning is disabled")

if os.getenv("CONFIRM_K8S_TEST_DATABASE") != "examrush_db":
    raise RuntimeError("Explicit test database confirmation required")

if os.environ["DB_USER"] == "examrush_user":
    raise RuntimeError("Use an approved administrative account")

password = os.environ["TEST_ACCOUNT_PASSWORD"]

if len(password) < 12:
    raise RuntimeError("Demo password must contain at least 12 characters")


with psycopg.connect(
    host=os.environ["DB_HOST"],
    port=os.getenv("DB_PORT", "5432"),
    dbname=os.environ["DB_NAME"],
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"]
) as conn:

    with conn.cursor() as cur:

        for i in range(1, 3):
            cur.execute(
                """
                UPDATE students
                SET email = %s, password_hash = %s
                WHERE student_id = %s
                AND (email IS NULL OR email = '' OR email = %s)
                """,
                (
                    f"student{i}@test.invalid",
                    generate_password_hash(password),
                    f"STU{i:04d}", f"student{i}@test.invalid"
                )
            )

            if cur.rowcount != 1:
                raise RuntimeError("Load test_seed.sql first")

        cur.execute(
            """
            UPDATE instructors
            SET email = %s, password_hash = %s
            WHERE email IN (%s, %s)
            AND instructor_name = 'Test Instructor'
            """,
            (
                "instructor1@test.invalid",
                generate_password_hash(password),
                "seed.instructor@test.invalid",
                "instructor1@test.invalid"
            )
        )

        if cur.rowcount != 1:
            raise RuntimeError("Expected one seed instructor")

        cur.execute(
            """
            INSERT INTO instructors
            (instructor_name, email, password_hash, department)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (email)
            DO UPDATE SET password_hash = EXCLUDED.password_hash
            WHERE instructors.instructor_name = 'Test Instructor 2'
            """,
            (
                "Test Instructor 2",
                "instructor2@test.invalid",
                generate_password_hash(password),
		"Computer Science",
            )
        )

        if cur.rowcount != 1:
            raise RuntimeError("Unexpected second instructor account")

print("Four Kubernetes demo accounts provisioned successfully.")
