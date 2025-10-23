from flask import Flask, request, jsonify, render_template
import matplotlib.pyplot as plt
import os
import re

app = Flask(__name__)

@app.route('/')
def home():
    return render_template("genrate.html")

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

if __name__ == "__main__":
    app.run(debug=True)
