import sqlite3

# Define the path to your SQLite database
DB_PATH = 'quiz_db.sqlite'

# Create a connection to the SQLite database
connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# Create the quiz_questions table if it doesn't already exist
cursor.execute('''
CREATE TABLE IF NOT EXISTS quiz_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_text TEXT NOT NULL,
    option_a TEXT NOT NULL,
    option_b TEXT NOT NULL,
    option_c TEXT NOT NULL,
    option_d TEXT NOT NULL,
    correct_option TEXT NOT NULL
)
''')

# Insert sample quiz questions if needed
questions = [
    ("What is the keyword to define a function in C?", "function", "void", "def", "fn", "void"),
    ("Which operator is used to access the value at a specific memory location?", "&", "#", "*", "@", "*"),
    ("What is the output of printf(\"%d\", 5 + 3);?", "5", "8", "53", "Error", "8")
]

# Insert the questions into the database
cursor.executemany('''
INSERT INTO quiz_questions (question_text, option_a, option_b, option_c, option_d, correct_option)
VALUES (?, ?, ?, ?, ?, ?)
''', questions)

# Commit changes and close the connection
connection.commit()
connection.close()

print("Database and table created successfully with sample questions.")
