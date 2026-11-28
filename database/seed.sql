BEGIN;

-- Define synthetic first and last names
WITH names AS (
    SELECT
        ARRAY[
            'Ahmed', 'Mohamed', 'Omar', 'Youssef',
            'Mostafa', 'Ali', 'Hassan', 'Khaled',
            'Mahmoud', 'Amr', 'Karim', 'Ziad',
            'Adam', 'Yassin', 'Seif', 'Abdullah',
            'Ibrahim', 'Tarek', 'Marwan', 'Hussein',
            'Mariam', 'Farida', 'Salma', 'Nour',
            'Malak', 'Hana', 'Jana', 'Laila',
            'Yasmin', 'Habiba', 'Menna', 'Sara',
            'Haneen', 'Khadija', 'Nouran', 'Nada',
            'Aya', 'Rana', 'Reem', 'Malika'
        ] AS first_names,

        ARRAY[
            'Ahmed', 'Mohamed', 'Hassan', 'Mahmoud',
            'Ibrahim', 'Khaled', 'Mostafa', 'Ali',
            'Hussein', 'Adel', 'Samir', 'Ashraf',
            'Tarek', 'Salah', 'Fathy', 'Wael',
            'Nabil', 'Gamal', 'Osama', 'Saad',
            'Kamel', 'Magdy', 'Farouk', 'Hamdy',
            'Mansour'
        ] AS last_names
)

-- Generate 1000 synthetic students
INSERT INTO students (student_id, student_name, department)
SELECT
    'STU' || LPAD(i::TEXT, 4, '0'),

    first_names[((i - 1) % 40) + 1]
    || ' ' ||
    last_names[((i - 1) / 40) + 1],

    CASE i % 4
        WHEN 0 THEN 'Data Science and AI'
        WHEN 1 THEN 'Cybersecurity'
        WHEN 2 THEN 'Software Engineering'
        ELSE 'Information Technology'
    END

FROM generate_series(1, 1000) AS i
CROSS JOIN names
ON CONFLICT (student_id) DO NOTHING;

COMMIT;
