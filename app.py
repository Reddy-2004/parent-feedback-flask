import os
from flask import Flask, render_template, request, redirect, url_for, flash
from ai_agent import analyze_feedback
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "feedback.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT,
            sentiment TEXT,
            category TEXT,
            summary TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "dev-secret-key")

@app.before_first_request
def setup():
    init_db()

@app.route("/", methods=["GET"])
def index():
    return render_template("feedback_form.html")

@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    message = request.form.get("message", "").strip()

    if not message:
        flash("Please write some feedback before submitting.", "warning")
        return redirect(url_for("index"))

    # Analyze using LangChain/OpenAI (or fallback)
    analysis = analyze_feedback(message)

    sentiment = analysis.get("sentiment", "Unknown")
    category = analysis.get("category", "General")
    summary = analysis.get("summary", "")

    # Save to simple SQLite DB
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO feedback (name, email, message, sentiment, category, summary) VALUES (?, ?, ?, ?, ?, ?)",
        (name, email, message, sentiment, category, summary)
    )
    conn.commit()
    conn.close()

    flash("Feedback submitted — thank you! The AI categorized it as: {} / {}".format(category, sentiment), "success")
    return render_template("feedback_result.html", name=name, email=email, message=message, analysis=analysis)

@app.route("/admin", methods=["GET"])
def admin():
    # Simple admin view to list feedback (no auth for demo)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name, email, message, sentiment, category, summary, created_at FROM feedback ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    return render_template("admin.html", rows=rows)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)), debug=True)
