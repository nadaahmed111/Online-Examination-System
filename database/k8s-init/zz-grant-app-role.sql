-- The current Flask prototype only reads these counts. Extend permissions
-- through a reviewed migration when backend features require more access.
GRANT SELECT ON TABLE students, exams, questions TO examrush_user;
