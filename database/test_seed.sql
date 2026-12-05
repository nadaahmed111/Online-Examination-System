BEGIN;

-- Create a synthetic instructor for testing
INSERT INTO instructors (
    instructor_name,
    email,
    password_hash,
    department
)
VALUES (
    'Test Instructor',
    'seed.instructor@test.invalid',
    'test_hash_only',
    'Computer Science'
)
ON CONFLICT (email) DO NOTHING;

-- Prevent duplicate questions within the same exam
CREATE UNIQUE INDEX IF NOT EXISTS unique_exam_question
ON questions (exam_id, question_text);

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


-- Create five sample exams
INSERT INTO exams (
    title, description, is_published,
    status, duration_minutes, instructor_id
)
SELECT
    e.title,
    e.description,
    FALSE,
    'draft',
    30,
    i.instructor_id
FROM instructors i
CROSS JOIN (
    VALUES
        ('Cloud Computing',
         'Fundamentals of cloud computing and virtualization'),

        ('Cyber and Information Security',
         'Fundamentals of cybersecurity and information protection'),

        ('Machine Learning',
         'Fundamentals of machine learning algorithms'),

        ('Internet of Things',
         'Fundamentals of IoT devices and communication'),

        ('Database Fundamentals',
         'Fundamentals of relational databases and SQL')
) AS e(title, description)
WHERE i.email = 'seed.instructor@test.invalid'
ON CONFLICT (instructor_id, title) DO NOTHING;

-- Cloud Computing exam questions
INSERT INTO questions (
    exam_id, question_text,
    option_a, option_b, option_c, option_d,
    correct_answer
)
SELECT e.exam_id, q.*
FROM exams e
CROSS JOIN (
    VALUES
    (
        'What is cloud computing?',
        'Local file storage',
        'Delivery of computing services over the internet',
        'Physical network installation',
        'Offline data processing',
        'B'
    ),
    (
        'Which technology allows multiple virtual machines to run on one physical server?',
        'Virtualization',
        'Encryption',
        'Compression',
        'Authentication',
        'A'
    ),
    (
        'What is the main purpose of a hypervisor?',
        'Encrypt files',
        'Create databases',
        'Create and manage virtual machines',
        'Design websites',
        'C'
    ),
    (
        'Which tool is used to create and run containers?',
        'Wireshark',
        'PostgreSQL',
        'Git',
        'Docker',
        'D'
    ),
    (
        'What is the main purpose of Kubernetes?',
        'Container orchestration',
        'Database management',
        'Code editing',
        'Network monitoring',
        'A'
    ),
    (
        'What does scalability mean?',
        'Deleting unused files',
        'Increasing or decreasing resources according to demand',
        'Changing passwords',
        'Stopping all services',
        'B'
    ),
    (
        'What is the purpose of a load balancer?',
        'Store passwords',
        'Create backups',
        'Distribute requests across multiple servers',
        'Install operating systems',
        'C'
    ),
    (
        'What does fault tolerance mean?',
        'Preventing users from accessing services',
        'Reducing storage capacity',
        'Removing network connections',
        'Continuing operation despite component failures',
        'D'
    ),
    (
        'Which cloud service model provides virtual machines and networking resources?',
        'IaaS',
        'SaaS',
        'PaaS',
        'DNS',
        'A'
    ),
    (
        'What is the purpose of persistent storage?',
        'Increase CPU speed',
        'Retain data after service restarts',
        'Delete temporary files',
        'Reduce network traffic',
        'B'
    )
) AS q (
    question_text,
    option_a, option_b, option_c, option_d,
    correct_answer
)
WHERE e.title = 'Cloud Computing'
AND e.instructor_id = (
    SELECT instructor_id
    FROM instructors
    WHERE email = 'seed.instructor@test.invalid'
)
ON CONFLICT (exam_id, question_text) DO NOTHING;




-- Cybersecurity exam questions
INSERT INTO questions (
    exam_id, question_text,
    option_a, option_b, option_c, option_d,
    correct_answer
)
SELECT e.exam_id, q.*
FROM exams e
CROSS JOIN (
    VALUES
    (
        'What does CIA stand for in cybersecurity?',
        'Control, Inspection, Authentication',
        'Computer, Internet, Access',
        'Confidentiality, Integrity, Availability',
        'Communication, Identity, Authorization',
        'C'
    ),
    (
        'What is phishing?',
        'A social engineering attack',
        'A data backup technique',
        'A network protocol',
        'An encryption algorithm',
        'A'
    ),
    (
        'Which tool is used to analyze network packets?',
        'Docker',
        'PostgreSQL',
        'Minikube',
        'Wireshark',
        'D'
    ),
    (
        'What is the main purpose of a firewall?',
        'Increase storage capacity',
        'Monitor and control network traffic',
        'Create virtual machines',
        'Compress files',
        'B'
    ),
    (
        'What is authentication?',
        'Deleting user accounts',
        'Encrypting network traffic',
        'Verifying the identity of a user',
        'Creating a database',
        'C'
    ),
    (
        'What is malware?',
        'Malicious software',
        'A programming language',
        'A network device',
        'A security policy',
        'A'
    ),
    (
        'Which technique helps prevent SQL injection?',
        'Disabling backups',
        'Increasing memory',
        'Using shorter passwords',
        'Using parameterized queries',
        'D'
    ),
    (
        'What is the purpose of encryption?',
        'Increase internet speed',
        'Protect data from unauthorized access',
        'Remove duplicate files',
        'Monitor CPU usage',
        'B'
    ),
    (
        'What does a denial-of-service attack target?',
        'Data formatting',
        'Password complexity',
        'Service availability',
        'Database normalization',
        'C'
    ),
    (
        'What is multi-factor authentication?',
        'Using multiple methods to verify identity',
        'Using multiple usernames',
        'Creating multiple databases',
        'Sharing passwords between users',
        'A'
    )
) AS q (
    question_text,
    option_a, option_b, option_c, option_d,
    correct_answer
)
WHERE e.title = 'Cyber and Information Security'
AND e.instructor_id = (
    SELECT instructor_id
    FROM instructors
    WHERE email = 'seed.instructor@test.invalid'
)
ON CONFLICT (exam_id, question_text) DO NOTHING;



-- Machine Learning exam questions
INSERT INTO questions (
    exam_id, question_text,
    option_a, option_b, option_c, option_d,
    correct_answer
)
SELECT e.exam_id, q.*
FROM exams e
CROSS JOIN (
    VALUES
    (
        'What is supervised learning?',
        'Learning without data',
        'Learning from labeled data',
        'Learning without labels',
        'Random data generation',
        'B'
    ),
    (
        'Which algorithm is used for clustering?',
        'Linear Regression',
        'Logistic Regression',
        'K-Means',
        'Naive Bayes',
        'C'
    ),
    (
        'What is overfitting?',
        'A model learns training data too closely and generalizes poorly',
        'A model performs equally well on all datasets',
        'A model has no features',
        'A model uses no training data',
        'A'
    ),
    (
        'What is the purpose of a test dataset?',
        'Train the model',
        'Remove all features',
        'Increase dataset size',
        'Evaluate performance on unseen data',
        'D'
    ),
    (
        'Which algorithm predicts continuous numerical values?',
        'K-Means',
        'Linear Regression',
        'Apriori',
        'DBSCAN',
        'B'
    ),
    (
        'What is feature scaling?',
        'Deleting all features',
        'Generating target labels',
        'Transforming features to comparable scales',
        'Duplicating records',
        'C'
    ),
    (
        'Which metric is commonly used for classification?',
        'Accuracy',
        'Mean Squared Error',
        'Mean Absolute Error',
        'Root Mean Squared Error',
        'A'
    ),
    (
        'What is the purpose of cross-validation?',
        'Delete missing values',
        'Increase the number of features',
        'Store model predictions',
        'Estimate model generalization performance',
        'D'
    ),
    (
        'What is unsupervised learning?',
        'Learning from labeled data',
        'Discovering patterns in unlabeled data',
        'Manually assigning predictions',
        'Training without any input data',
        'B'
    ),
    (
        'What is a confusion matrix used for?',
        'Scaling numerical features',
        'Detecting missing values',
        'Evaluating classification performance',
        'Generating synthetic data',
        'C'
    )
) AS q (
    question_text,
    option_a, option_b, option_c, option_d,
    correct_answer
)
WHERE e.title = 'Machine Learning'
AND e.instructor_id = (
    SELECT instructor_id
    FROM instructors
    WHERE email = 'seed.instructor@test.invalid'
)
ON CONFLICT (exam_id, question_text) DO NOTHING;



-- Internet of Things exam questions
INSERT INTO questions (
    exam_id, question_text,
    option_a, option_b, option_c, option_d,
    correct_answer
)
SELECT e.exam_id, q.*
FROM exams e
CROSS JOIN (
    VALUES
    (
        'What does IoT stand for?',
        'Internet of Technology',
        'Integration of Tools',
        'Internet of Things',
        'Information of Things',
        'C'
    ),
    (
        'What is the main purpose of a sensor?',
        'Collect data from the physical environment',
        'Store passwords',
        'Create virtual machines',
        'Display web pages',
        'A'
    ),
    (
        'Which device is commonly used in IoT projects?',
        'Firewall',
        'Printer',
        'Monitor',
        'ESP32',
        'D'
    ),
    (
        'Which protocol commonly uses the publish-subscribe model?',
        'FTP',
        'MQTT',
        'SMTP',
        'ARP',
        'B'
    ),
    (
        'What is the role of an MQTT broker?',
        'Measure temperature',
        'Generate electricity',
        'Manage and distribute messages',
        'Control battery voltage',
        'C'
    ),
    (
        'What is an actuator?',
        'A device that performs a physical action',
        'A device that only stores data',
        'A database table',
        'A communication protocol',
        'A'
    ),
    (
        'What does GPIO stand for?',
        'General Protocol Internet Operation',
        'Global Processing Input Output',
        'General Power Internal Output',
        'General Purpose Input Output',
        'D'
    ),
    (
        'Which technology uses radio waves for identification?',
        'HTTP',
        'RFID',
        'SQL',
        'HTML',
        'B'
    ),
    (
        'What is the purpose of edge computing?',
        'Remove all sensors',
        'Send all data to distant servers',
        'Process data close to its source',
        'Disable network communication',
        'C'
    ),
    (
        'Which sensor is used to measure weight?',
        'Load cell',
        'Temperature sensor',
        'Light sensor',
        'Humidity sensor',
        'A'
    )
) AS q (
    question_text,
    option_a, option_b, option_c, option_d,
    correct_answer
)
WHERE e.title = 'Internet of Things'
AND e.instructor_id = (
    SELECT instructor_id
    FROM instructors
    WHERE email = 'seed.instructor@test.invalid'
)
ON CONFLICT (exam_id, question_text) DO NOTHING;



-- Database Fundamentals exam questions
INSERT INTO questions (
    exam_id, question_text,
    option_a, option_b, option_c, option_d,
    correct_answer
)
SELECT e.exam_id, q.*
FROM exams e
CROSS JOIN (
    VALUES
    (
        'What does SQL stand for?',
        'Structured Query Language',
        'System Query Logic',
        'Standard Question Language',
        'Sequential Query List',
        'A'
    ),
    (
        'What is the purpose of a primary key?',
        'Delete duplicate tables',
        'Uniquely identify each record',
        'Encrypt database records',
        'Sort all columns',
        'B'
    ),
    (
        'What is the purpose of a foreign key?',
        'Generate random values',
        'Delete database records',
        'Establish a relationship between tables',
        'Increase storage capacity',
        'C'
    ),
    (
        'Which SQL command retrieves data?',
        'INSERT',
        'UPDATE',
        'DELETE',
        'SELECT',
        'D'
    ),
    (
        'Which SQL command adds new records?',
        'INSERT',
        'SELECT',
        'DROP',
        'ALTER',
        'A'
    ),
    (
        'What is PostgreSQL?',
        'A programming language',
        'A relational database management system',
        'A web browser',
        'An operating system',
        'B'
    ),
    (
        'What is the purpose of database normalization?',
        'Duplicate all records',
        'Increase data redundancy',
        'Reduce redundancy and improve data integrity',
        'Remove all relationships',
        'C'
    ),
    (
        'Which SQL clause filters records based on a condition?',
        'ORDER BY',
        'GROUP BY',
        'FROM',
        'WHERE',
        'D'
    ),
    (
        'Which SQL command permanently saves a transaction?',
        'COMMIT',
        'ROLLBACK',
        'SELECT',
        'BEGIN',
        'A'
    ),
    (
        'What is the purpose of a NOT NULL constraint?',
        'Allow duplicate primary keys',
        'Prevent a column from containing NULL values',
        'Delete empty tables',
        'Automatically encrypt data',
        'B'
    )
) AS q (
    question_text,
    option_a, option_b, option_c, option_d,
    correct_answer
)
WHERE e.title = 'Database Fundamentals'
AND e.instructor_id = (
    SELECT instructor_id
    FROM instructors
    WHERE email = 'seed.instructor@test.invalid'
)
ON CONFLICT (exam_id, question_text) DO NOTHING;

COMMIT;
