import os
import psycopg
from werkzeug.security import generate_password_hash

password = "TestLogin123!"

if os.environ["DB_NAME"] != "examrush_fresh":
    raise RuntimeError("Use the local test database only")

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
                """,
                (
                    f"student{i}@test.invalid",
                    generate_password_hash(password),
                    f"STU{i:04d}"
                )
            )

            if cur.rowcount != 1:
                raise RuntimeError("Load test_seed.sql first")

        cur.execute(
            """
            UPDATE instructors
            SET email = %s, password_hash = %s
            WHERE email IN (%s, %s)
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
            """,
            (
                "Test Instructor 2",
                "instructor2@test.invalid",
                generate_password_hash(password),
		"Computer Science",
            )
        )

print("Test accounts created successfully.")
