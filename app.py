"""
Expense Tracker Web App — Flask + SQLite
Run: python app.py  →  http://127.0.0.1:5000
"""

import sqlite3
from datetime import datetime, date
from flask import (Flask, request, render_template,
                   redirect, url_for, session, jsonify, flash)
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

DB = "expenses.db"

CATEGORIES = [
    "Food & Dining", "Transportation", "Shopping", "Entertainment",
    "Health & Medical", "Bills & Utilities", "Education",
    "Travel", "Groceries", "Other"
]

# ── Database Setup ────────────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT    UNIQUE NOT NULL,
                password TEXT    NOT NULL,
                budget   REAL    DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS expenses (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                title       TEXT    NOT NULL,
                amount      REAL    NOT NULL,
                category    TEXT    NOT NULL,
                date        TEXT    NOT NULL,
                note        TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
        """)

init_db()

# ── Auth helpers ──────────────────────────────────────────────────────────────
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        if not username or not password:
            flash("All fields are required.", "error")
            return render_template("register.html")
        try:
            with get_db() as conn:
                conn.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    (username, generate_password_hash(password))
                )
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username already taken.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        with get_db() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()
        if user and check_password_hash(user["password"], password):
            session["user_id"]  = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    uid = session["user_id"]
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    with get_db() as conn:
        expenses = conn.execute(
            "SELECT * FROM expenses WHERE user_id=? AND date LIKE ? ORDER BY date DESC",
            (uid, f"{month}%")
        ).fetchall()
        user = conn.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    total = sum(e["amount"] for e in expenses)
    budget = user["budget"] or 0
    over_budget = total > budget if budget > 0 else False
    return render_template("dashboard.html",
        expenses=expenses, total=total, budget=budget,
        over_budget=over_budget, month=month,
        categories=CATEGORIES, username=session["username"])

@app.route("/add", methods=["POST"])
@login_required
def add_expense():
    uid   = session["user_id"]
    title = request.form["title"].strip()
    try:
        amount = float(request.form["amount"])
        if amount <= 0:
            raise ValueError
    except ValueError:
        flash("Enter a valid positive amount.", "error")
        return redirect(url_for("dashboard"))
    category = request.form["category"]
    exp_date = request.form["date"] or date.today().isoformat()
    note     = request.form.get("note","").strip()
    with get_db() as conn:
        conn.execute(
            "INSERT INTO expenses (user_id,title,amount,category,date,note) VALUES (?,?,?,?,?,?)",
            (uid, title, amount, category, exp_date, note)
        )
    flash("Expense added successfully!", "success")
    return redirect(url_for("dashboard"))

@app.route("/delete/<int:expense_id>", methods=["POST"])
@login_required
def delete_expense(expense_id):
    with get_db() as conn:
        conn.execute(
            "DELETE FROM expenses WHERE id=? AND user_id=?",
            (expense_id, session["user_id"])
        )
    flash("Expense deleted.", "success")
    return redirect(url_for("dashboard"))

@app.route("/set_budget", methods=["POST"])
@login_required
def set_budget():
    try:
        budget = float(request.form["budget"])
    except ValueError:
        flash("Invalid budget value.", "error")
        return redirect(url_for("dashboard"))
    with get_db() as conn:
        conn.execute("UPDATE users SET budget=? WHERE id=?", (budget, session["user_id"]))
    flash(f"Monthly budget set to ₹{budget:,.2f}", "success")
    return redirect(url_for("dashboard"))

@app.route("/api/chart_data")
@login_required
def chart_data():
    """Return JSON for Chart.js charts."""
    uid   = session["user_id"]
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    with get_db() as conn:
        rows = conn.execute(
            "SELECT category, SUM(amount) as total FROM expenses WHERE user_id=? AND date LIKE ? GROUP BY category",
            (uid, f"{month}%")
        ).fetchall()
        # Last 6 months trend
        monthly = conn.execute("""
            SELECT strftime('%Y-%m', date) as mo, SUM(amount) as total
            FROM expenses WHERE user_id=?
            GROUP BY mo ORDER BY mo DESC LIMIT 6
        """, (uid,)).fetchall()
    return jsonify({
        "category_labels": [r["category"] for r in rows],
        "category_data":   [round(r["total"],2) for r in rows],
        "monthly_labels":  [r["mo"] for r in reversed(monthly)],
        "monthly_data":    [round(r["total"],2) for r in reversed(monthly)],
    })

if __name__ == "__main__":
    app.run(debug=True)
