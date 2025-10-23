from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

DB_PATH = 'quiz.db'

@app.route('/quiz')
def quiz():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
from flask import Flask, request, jsonify, render_template
import google.generativeai as genai
import os

app = Flask(__name__)

# Correct way to configure API key
genai.configure(api_key="enter your api key")

# Initialize the model (using Flash for faster responses)
model = genai.GenerativeModel("gemini-1.5-flash")

@app.route('/')
def home():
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

if __name__ == '__main__':
    app.run(debug=False)
    # Fetch all quiz questions from the database
    cursor.execute("SELECT id, question, option1, option2, option3, option4 FROM quiz_questions")
    questions = cursor.fetchall()
    conn.close()

    return render_template('quiz.html', questions=questions)

@app.route('/submit-quiz', methods=['POST'])
def submit_quiz():
    answers = request.json.get('answers')
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    score = 0
    for question_id, user_answer in answers.items():
        cursor.execute("SELECT correct_answer FROM quiz_questions WHERE id = ?", (question_id,))
        correct_answer = cursor.fetchone()[0]
        if correct_answer == user_answer:
            score += 1

    conn.close()
    return jsonify({'score': score})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
