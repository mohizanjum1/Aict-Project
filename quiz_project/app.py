from flask import Flask, render_template, request
import json
import logging
import socket

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.DEBUG)
app.logger.setLevel(logging.DEBUG)

def get_local_ip():
    """Get the local IP address of the machine"""
    try:
        # Connect to a public DNS server to determine local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

with open('questions.json', encoding='utf-8') as f:
    questions = json.load(f)

# Extract unique categories from questions
categories = sorted(set(q.get('category', 'uncategorized') for q in questions))
app.logger.info(f"Available categories: {categories}")

@app.route('/')
def home():
    app.logger.info(f"Home route accessed with categories: {categories}")
    return render_template('index.html', categories=categories)

@app.route('/quiz')
def quiz():
    try:
        category = request.args.get('category', 'all')
        app.logger.info(f"Category requested: {category}")
        filtered = [q for q in questions if category == 'all' or q.get('category') == category]
        app.logger.info(f"Filtered questions count: {len(filtered)}")
        return render_template('quiz.html', questions=filtered, category=category, categories=categories)
    except Exception as e:
        app.logger.error(f"Error in /quiz route: {str(e)}", exc_info=True)
        return f"An error occurred: {str(e)}", 500

@app.route('/submit', methods=['POST'])
def submit():
    try:
        answers = request.form
        category = answers.get('category', 'all')
        app.logger.info(f"Submit category: {category}")
        filtered = [q for q in questions if category == 'all' or q.get('category') == category]
        app.logger.info(f"Submit filtered count: {len(filtered)}")
        score = 0
        incorrect = []
        for i, q in enumerate(filtered):
            selected = answers.get(str(i))
            if selected == q['answer']:
                score += 1
            else:
                incorrect.append({
                    'question': q['question'],
                    'selected': selected,
                    'correct': q['answer']
                })
        app.logger.info(f"Score: {score}/{len(filtered)}")
        return render_template('result.html', score=score, total=len(filtered), incorrect=incorrect)
    except Exception as e:
        app.logger.error(f"Error in /submit route: {str(e)}", exc_info=True)
        return f"An error occurred: {str(e)}", 500

if __name__ == '__main__':
    local_ip = get_local_ip()
    port = 5000
    print(f"\n{'='*60}")
    print(f"Math Quiz App is Running!")
    print(f"{'='*60}")
    print(f"Local access:     http://127.0.0.1:{port}")
    print(f"Network access:   http://{local_ip}:{port}")
    print(f"{'='*60}\n")
    app.run(debug=True, host='0.0.0.0', port=port)