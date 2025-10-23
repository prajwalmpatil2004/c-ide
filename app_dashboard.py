from flask import Flask, render_template, request, redirect, url_for, jsonify, session
import subprocess
import mysql.connector
import matplotlib.pyplot as plt
import os
import re
import google.generativeai as genai

from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
genai.configure(api_key="enter your api key")

# Initialize the model (using Flash for faster responses)
model = genai.GenerativeModel("gemini-1.5-flash")
app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Required for session management
CORS(app)  # Enable CORS for handling Unity WebGL requests

# Database Connection Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',         # Replace with your MySQL username
    'password': 'root',     # Replace with your MySQL password
    'database': 'fun_learning',
    'charset': 'utf8'
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
        else:
            print("Failed to connect to the database.")
            return None
    except Error as e:
        print(f"Error while connecting to MySQL: {e}")
        return None

# Route to render the HTML page (Login & Signup)
@app.route('/')
def home():
    return render_template('index1.html')

# Route for user signup
@app.route('/signup', methods=['POST'])
def signup():
    if request.method == 'POST':
        full_name = request.form['full_name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        # Check if passwords match
        if password != confirm_password:
            return render_template('index1.html', error="Passwords do not match!")

        # Hash password
        hashed_password = generate_password_hash(password)

        connection = get_db_connection()
        if connection is None:
            return "Database connection failed!", 500

        cursor = connection.cursor()

        # Check if user already exists
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        if cursor.fetchone():
            return render_template('index1.html', error="User already exists!")

        # Insert user into the database
        cursor.execute('INSERT INTO users (full_name, email, password) VALUES (%s, %s, %s)',
                       (full_name, email, hashed_password))
        connection.commit()

        cursor.close()
        connection.close()

        # Set session data after signup
        session['email'] = email
        return render_template('index1.html', success="Signup successful, you are now logged in!")


# Route for user login
@app.route('/login', methods=['POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        connection = get_db_connection()
        if connection is None:
            return "Database connection failed!", 500

        cursor = connection.cursor()
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        user = cursor.fetchone()

        if user is None:
            return "User not found!", 400

        # Verify password
        if not check_password_hash(user[3], password):  # Assuming user[3] is the password column
            return "Incorrect password!", 400

        cursor.close()
        connection.close()

        # Set session data after successful login
        session['email'] = email

        # Redirect to dashboard after login
        return redirect(url_for('dashboard'))

# Route for dashboard
@app.route('/dashboard')
def dashboard():
    if 'email' not in session:
        return redirect(url_for('home'))  # Redirect to home if not logged in

    return render_template('dashboard.html')

@app.route('/ide')
def ide():
    # Dummy test cases for the IDE; replace with your own logic
    questions = [
    {
        "id": 1,
        "title": "Hello, World!",
        "input": "",
        "expected_output": "Hello, World!\n"
    },
    {
        "id": 2,
        "title": "Simple Addition take a=5 and b=3 o/p should be 8",
        "input": "5 3\n",
        "expected_output": "8\n"
    },
    {
        "id": 3,
        "title": "Swap Two Numbers take a=10 and b=20 expected a=20 b=10",
        "input": "10 20\n",
        "expected_output": "20 10\n"
    },
    {
        "id": 4,
        "title": "Check Even or Odd take 15 and print Odd",
        "input": "15\n",
        "expected_output": "Odd\n"
    },
    {
        "id": 5,
        "title": "Find the Largest Number take 8 12 5 expected 12",
        "input": "8 12 5\n",
        "expected_output": "12\n"
    },
    {
        "id": 6,
        "title": "Factorial of a Number take 5 and expected 120",
        "input": "5\n",
        "expected_output": "120\n"
    },
    {
        "id": 7,
        "title": "Sum of Natural Numbers take length of 4 expected 10",
        "input": "4\n",
        "expected_output": "10\n"
    },
    {
        "id": 8,
        "title": "Check Prime Number take 29 expected Prime",
        "input": "29\n",
        "expected_output": "Prime\n"
    },
    {
        "id": 9,
        "title": "Count Number of Digits take 12345 and expected 5",
        "input": "12345\n",
        "expected_output": "5\n"
    },
    {
        "id": 10,
        "title": "Reverse a Number take 1234 expected 4321",
        "input": "1234\n",
        "expected_output": "4321\n"
    },
    {
        "id": 11,
        "title": "Find GCD of Two Numbers take 48 18 expected 6",
        "input": "48 18\n",
        "expected_output": "6\n"
    },
    {
        "id": 12,
        "title": "Fibonacci Series up to N take 5 size and expected 0 1 1 2 3",
        "input": "5\n",
        "expected_output": "0 1 1 2 3\n"
    },
    {
        "id": 13,
        "title": "Check Palindrome take 12321 expected Palindrome",
        "input": "12321\n",
        "expected_output": "Palindrome\n"
    },
    {
        "id": 14,
        "title": "Count Vowels in a String take hello world expected 3",
        "input": "hello world\n",
        "expected_output": "3\n"
    },
    {
        "id": 15,
        "title": "Find the Sum of an Array take 4 5 6 7 expected 22",
        "input": "4 5 6 7\n",
        "expected_output": "22\n"
    },
    {
        "id": 16,
        "title": "Convert Celsius to Fahrenheit take 25 expected 77",
        "input": "25\n",
        "expected_output": "77\n"
    },
    {
        "id": 17,
        "title": "Find the Smallest Number take 34 12 45 7 expected 7",
        "input": "34 12 45 7\n",
        "expected_output": "7\n"
    },
    {
        "id": 18,
        "title": "Count Occurrences of a Character take programming expected 2",
        "input": "programming r\n",
        "expected_output": "2\n"
    },
    {
        "id": 19,
        "title": "Check Armstrong Number take 153 expected Armstrong",
        "input": "153\n",
        "expected_output": "Armstrong\n"
    },
    # Add more questions here as needed...
]
    return render_template('ide.html', questions=questions)

@app.route('/compile', methods=['POST'])
def compile_code():
    # Get the data sent from the client
    try:
        data = request.get_json()
        question_id = data.get('question_id')
        code = data.get('code')

        if not question_id or not code:
            return jsonify({'error': 'Missing question ID or code'}), 400

        # Dummy questions list, replace with your database or logic
        questions = [
    {
        "id": 1,
        "title": "Hello, World!",
        "input": "",
        "expected_output": "Hello, World!\n"
    },
    {
        "id": 2,
        "title": "Simple Addition take a=5 and b=3 o/p should be 8",
        "input": "5 3\n",
        "expected_output": "8\n"
    },
    {
        "id": 3,
        "title": "Swap Two Numbers take a=10 and b=20 expected a=20 b=10",
        "input": "10 20\n",
        "expected_output": "20 10\n"
    },
    {
        "id": 4,
        "title": "Check Even or Odd take 15 and print Odd",
        "input": "15\n",
        "expected_output": "Odd\n"
    },
    {
        "id": 5,
        "title": "Find the Largest Number take 8 12 5 expected 12",
        "input": "8 12 5\n",
        "expected_output": "12\n"
    },
    {
        "id": 6,
        "title": "Factorial of a Number take 5 and expected 120",
        "input": "5\n",
        "expected_output": "120\n"
    },
    {
        "id": 7,
        "title": "Sum of Natural Numbers take length of 4 expected 10",
        "input": "4\n",
        "expected_output": "10\n"
    },
    {
        "id": 8,
        "title": "Check Prime Number take 29 expected Prime",
        "input": "29\n",
        "expected_output": "Prime\n"
    },
    {
        "id": 9,
        "title": "Count Number of Digits take 12345 and expected 5",
        "input": "12345\n",
        "expected_output": "5\n"
    },
    {
        "id": 10,
        "title": "Reverse a Number take 1234 expected 4321",
        "input": "1234\n",
        "expected_output": "4321\n"
    },
    {
        "id": 11,
        "title": "Find GCD of Two Numbers take 48 18 expected 6",
        "input": "48 18\n",
        "expected_output": "6\n"
    },
    {
        "id": 12,
        "title": "Fibonacci Series up to N take 5 size and expected 0 1 1 2 3",
        "input": "5\n",
        "expected_output": "0 1 1 2 3\n"
    },
    {
        "id": 13,
        "title": "Check Palindrome take 12321 expected Palindrome",
        "input": "12321\n",
        "expected_output": "Palindrome\n"
    },
    {
        "id": 14,
        "title": "Count Vowels in a String take hello world expected 3",
        "input": "hello world\n",
        "expected_output": "3\n"
    },
    {
        "id": 15,
        "title": "Find the Sum of an Array take 4 5 6 7 expected 22",
        "input": "4 5 6 7\n",
        "expected_output": "22\n"
    },
    {
        "id": 16,
        "title": "Convert Celsius to Fahrenheit take 25 expected 77",
        "input": "25\n",
        "expected_output": "77\n"
    },
    {
        "id": 17,
        "title": "Find the Smallest Number take 34 12 45 7 expected 7",
        "input": "34 12 45 7\n",
        "expected_output": "7\n"
    },
    {
        "id": 18,
        "title": "Count Occurrences of a Character take programming expected 2",
        "input": "programming r\n",
        "expected_output": "2\n"
    },
    {
        "id": 19,
        "title": "Check Armstrong Number take 153 expected Armstrong",
        "input": "153\n",
        "expected_output": "Armstrong\n"
    },
    # Add more questions here as needed...
]

        # Find the test case by ID
        question = next((q for q in questions if q['id'] == int(question_id)), None)
        if not question:
            return jsonify({'error': 'Question not found!'}), 404

        input_data = question['input']
        expected_output = question['expected_output']

        # Save the code to a temporary C file
        temp_file_path = "temp_code.c"
        with open(temp_file_path, 'w') as f:
            f.write(code)

        # Compile the C code
        compile_process = subprocess.run(['gcc', temp_file_path, '-o', 'temp_program'], capture_output=True, text=True)

        if compile_process.returncode != 0:
            return jsonify({'error': compile_process.stderr}), 400

        # Run the code with the predefined input
        run_process = subprocess.run(['./temp_program'], input=input_data, capture_output=True, text=True)

        if run_process.returncode != 0:
            return jsonify({'error': "Error while running the code: " + run_process.stderr}), 400

        # Check if the output matches the expected output
        if run_process.stdout.strip() == expected_output.strip():
            return jsonify({'message': 'Test case passed successfully! You can now proceed.'})
        else:
            return jsonify({
                'message': 'Test case failed. Please try again.',
                'expected_output': expected_output,
                'actual_output': run_process.stdout
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/vidoes')
def videos():
    return render_template('vidoes.html')

@app.route('/index')
def games():
    return render_template('index.html')

@app.route('/quiz')
def quiz():
    # Connect to the database
    conn = get_db_connection()
    if conn is None:
        return "Database connection failed!", 500

    cursor = conn.cursor()

    # Fetch all quiz questions from the database
    cursor.execute("SELECT id, question, option1, option2, option3, option4 FROM quiz_questions")
    questions = cursor.fetchall()
    conn.close()

    # Prepare questions in a format Flask template can use
    quiz_data = [
        {
            'id': q[0],
            'question': q[1],
            'options': [q[2], q[3], q[4], q[5]]
        }
        for q in questions
    ]

    return render_template('quiz.html', questions=quiz_data)

@app.route('/submit-quiz', methods=['POST'])
def submit_quiz():
    answers = request.json.get('answers')

    conn = get_db_connection()
    if conn is None:
        return "Database connection failed!", 500

    cursor = conn.cursor()

    score = 0
    for question_id, user_answer in answers.items():
        cursor.execute("SELECT correct_answer FROM quiz_questions WHERE id = %s", (question_id,))
        result = cursor.fetchone()
        if result:
            correct_answer = result[0]
            if correct_answer == user_answer:
                score += 1

    conn.close()
    return jsonify({'score': score})

@app.route('/analyze')
def analyze():
    return render_template('analyze.html')

@app.route('/analyze', methods=['POST'])
def analyze_code():
    try:
        # Validate input
        data = request.json
        if not data or 'code' not in data or 'language' not in data:
            return jsonify({"error": "Invalid input. Require 'code' and 'language'"}), 400

        # Prepare prompt for code analysis
        prompt = f"Analyze this {data['language']} code and provide a detailed, comprehensive explanation. " \
                 f"Include insights about potential improvements, best practices, and any potential issues:\n\n{data['code']}"

        # Generate content using Gemini
        response = model.generate_content(prompt)

        # Return the analysis
        return jsonify({
            "description": response.text
        }), 200

    except Exception as e:
        app.logger.error(f"Analysis error: {str(e)}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500



@app.route('/genrate')
def genrate():
    return render_template('genrate.html')

@app.route('/generate-flowchart', methods=['POST'])
def generate_flowchart():
    # Check if the content type is JSON
    if not request.is_json:
        return jsonify({'error': 'Invalid Content-Type. Must be application/json'}), 415

    data = request.get_json()  # Parse the incoming JSON data
    code = data.get('code', '')

    if not code:
        return jsonify({'error': 'No code provided'}), 400

    try:
        # Parse the code to extract flowchart steps
        steps = parse_code_to_steps(code)

        # Generate flowchart dynamically
        output_file = "static/flowchart.png"
        os.makedirs('static', exist_ok=True)
        generate_flowchart_image(steps, output_file)

        return jsonify({'image_url': f"/{output_file}"})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def parse_code_to_steps(code):
    """
    Parse the input C code and extract flowchart steps.
    """
    steps = []
    lines = code.split('\n')

    for line in lines:
        line = line.strip()

        # Detect start of the program
        if line.startswith("int main"):
            steps.append(("Start", "oval"))
        elif re.match(r"\bif\b.*\(.*\)", line):
            condition = re.findall(r"if\s*\((.*)\)", line)[0]
            steps.append((f"if: {condition}", "diamond"))
        elif re.match(r"\belse\b", line):
            steps.append(("Else", "diamond"))
        elif re.match(r"\bwhile\b.*\(.*\)|\bfor\b.*\(.*\)", line):
            loop = re.findall(r"while\s*\((.*)\)|for\s*\((.*)\)", line)
            steps.append((f"Loop: {loop[0][0] or loop[0][1]}", "diamond"))
        elif re.match(r"printf|scanf", line):
            steps.append((f"IO: {line}", "rectangle"))
        elif re.match(r"\breturn\b", line):
            steps.append(("End", "oval"))
        elif re.match(r".+=.+;", line):  # Assignment statement
            steps.append((f"Process: {line}", "rectangle"))

    if not any(step[0] == "End" for step in steps):
        steps.append(("End", "oval"))

    return steps

def generate_flowchart_image(steps, output_file):
    """
    Generate a flowchart image based on the steps.
    """
    fig, ax = plt.subplots(figsize=(6, len(steps) * 1.5))
    ax.axis('off')

    # Positioning of elements
    y_positions = [0.9 - i * 0.15 for i in range(len(steps))]
    positions = {step[0]: (0.5, y) for step, y in zip(steps, y_positions)}

    # Draw elements
    for step, pos in zip(steps, y_positions):
        label, shape = step
        if shape == "diamond":
            ax.text(0.5, pos, label, ha='center', va='center',
                    bbox=dict(boxstyle="round4", edgecolor="black", facecolor="lightblue"))
        elif shape == "rectangle":
            ax.text(0.5, pos, label, ha='center', va='center',
                    bbox=dict(boxstyle="round,pad=0.3", edgecolor="black", facecolor="orange"))
        elif shape == "oval":
            ax.text(0.5, pos, label, ha='center', va='center',
                    bbox=dict(boxstyle="circle", edgecolor="black", facecolor="yellow"))

    # Draw connections
    for i in range(len(steps) - 1):
        start = (0.5, y_positions[i])
        end = (0.5, y_positions[i + 1])
        ax.annotate("", xy=end, xytext=start, arrowprops=dict(arrowstyle="->", lw=1.5))

    # Save the flowchart image
    plt.savefig(output_file, bbox_inches='tight', dpi=300)
    plt.close()



@app.route('/profile')
def profile():
    return render_template('profile.html')



if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
