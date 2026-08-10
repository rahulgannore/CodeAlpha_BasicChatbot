from flask import Flask, render_template, jsonify, request
from datetime import datetime
import ast
import operator as op
import re

app = Flask(__name__)

# Simple rule-based intents: intentionally transparent and offline.
INTENTS = {
    "greeting": {
        "patterns": ["hello", "hi", "hey", "namaste", "good morning", "good evening"],
        "responses": [
            "Hello! I'm NOVA. How can I help you today?",
            "Hey! 👋 What would you like to know?",
            "Namaste! I'm ready to help."
        ]
    },
    "thanks": {
        "patterns": ["thank you", "thanks", "thx"],
        "responses": ["You're welcome! 😊", "Anytime!", "Happy to help."]
    },
    "name": {
        "patterns": ["your name", "who are you", "what are you"],
        "responses": ["I'm NOVA, a Python-powered assistant built with Flask."]
    },
    "help": {
        "patterns": ["help", "what can you do", "commands", "features"],
        "responses": [
            "I can chat, answer common programming questions, tell the current date/time, perform basic calculations, and explain my available commands."
        ]
    },
    "python": {
        "patterns": ["what is python", "python", "learn python"],
        "responses": [
            "Python is a high-level programming language known for readable syntax. It's widely used for web development, automation, data science and AI."
        ]
    },
    "flask": {
        "patterns": ["what is flask", "flask"],
        "responses": [
            "Flask is a lightweight Python web framework. It is useful for building web applications and APIs."
        ]
    },
    "html": {
        "patterns": ["what is html", "html"],
        "responses": [
            "HTML stands for HyperText Markup Language. It defines the structure of web pages."
        ]
    },
    "css": {
        "patterns": ["what is css", "css"],
        "responses": [
            "CSS controls the presentation of web pages, including layout, colors, spacing, typography and responsive design."
        ]
    },
    "javascript": {
        "patterns": ["what is javascript", "javascript", "js"],
        "responses": [
            "JavaScript is a programming language commonly used to make web pages interactive and dynamic."
        ]
    }
}

def calculate(expression):
    expression = expression.strip()
    if len(expression) > 60 or not re.fullmatch(r"[0-9+\-*/().% ]+", expression):
        return None

    allowed = {
        ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul,
        ast.Div: op.truediv, ast.Mod: op.mod,
        ast.USub: op.neg, ast.UAdd: op.pos
    }

    try:
        tree = ast.parse(expression, mode="eval")
        def evaluate(node):
            if isinstance(node, ast.Expression):
                return evaluate(node.body)
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in allowed:
                return allowed[type(node.op)](evaluate(node.left), evaluate(node.right))
            if isinstance(node, ast.UnaryOp) and type(node.op) in allowed:
                return allowed[type(node.op)](evaluate(node.operand))
            raise ValueError
        result = evaluate(tree)
        if abs(result) > 10**12:
            return None
        return result
    except Exception:
        return None

def chatbot(message):
    text = message.strip()
    lower = text.lower()

    if not text:
        return "Please type a message and I'll do my best to help."

    # Time/date
    if any(p in lower for p in ["time", "current time", "what time"]):
        return f"The current server time is {datetime.now().strftime('%I:%M:%S %p')}."

    if any(p in lower for p in ["date today", "today's date", "what date", "today date"]):
        return f"Today's date is {datetime.now().strftime('%d %B %Y')}."

    # Basic calculator
    calc_text = re.sub(r"^(calculate|calc|what is)\s+", "", lower).strip()
    if re.fullmatch(r"[0-9+\-*/().% ]+", calc_text) and any(c.isdigit() for c in calc_text):
        result = calculate(calc_text)
        if result is not None:
            return f"Result: {result:g}" if isinstance(result, float) else f"Result: {result}"

    for intent in INTENTS.values():
        for pattern in intent["patterns"]:
            if pattern in lower:
                return intent["responses"][0]

    return (
        "I'm still learning. Try asking about Python, Flask, HTML, CSS, JavaScript, "
        "the current time/date, or say 'help' to see what I can do."
    )

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")
    return jsonify({"reply": chatbot(message)})

@app.route("/api/health")
def health():
    return jsonify({"status": "online", "bot": "NOVA"})

if __name__ == "__main__":
    app.run(debug=True)
