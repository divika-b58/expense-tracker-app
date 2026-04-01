# 💰 Expense Tracker Web App

A full-stack personal finance tracking web app built with **Flask + SQLite**. Features user authentication, expense categorization, budget alerts, and dynamic Chart.js visualizations.

![Python](https://img.shields.io/badge/Python-3.9+-blue) ![Flask](https://img.shields.io/badge/Flask-3.0-green) ![SQLite](https://img.shields.io/badge/SQLite-3-lightgrey)

## 📁 Project Structure
```
expense_tracker/
├── app.py                  # Flask app — routes, DB logic, API
├── requirements.txt        # Python dependencies
├── render.yaml             # Render.com deployment config
├── expenses.db             # SQLite database (auto-created on first run)
├── templates/
│   ├── base.html           # Shared layout (navbar, flash messages)
│   ├── login.html          # Login page
│   ├── register.html       # Registration page
│   └── dashboard.html      # Main dashboard with charts & table
└── static/                 # (Optional) custom CSS/JS assets
```

## 🚀 Run Locally
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python app.py

# 3. Open browser
http://127.0.0.1:5000

# 4. Register a new account and start adding expenses!
```

## ☁️ Deploy on Render (Free)
1. Push this folder to a **GitHub repository**
2. Go to [render.com](https://render.com) → **New** → **Web Service**
3. Connect your GitHub repo
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Environment Variable:** `SECRET_KEY` → any random string
5. Click **Deploy** ✅

> ⚠️ **Note:** Render's free tier uses ephemeral storage — the SQLite database resets on redeploy. For production, upgrade to PostgreSQL using `flask-sqlalchemy`.

## ⚙️ Tech Stack
| Component | Technology |
|---|---|
| Language | Python 3.9+ |
| Web Framework | Flask |
| Database | SQLite (via `sqlite3`) |
| Auth | Werkzeug password hashing |
| Charts | Chart.js 4 (CDN) |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Deployment | Gunicorn + Render |

## ✨ Features
- ✅ User registration & login with hashed passwords
- ✅ Add, view, and delete expenses
- ✅ 10 expense categories
- ✅ Monthly budget setting with over-budget alerts
- ✅ Month-wise filtering of expenses
- ✅ Pie chart — spending by category
- ✅ Bar chart — last 6 months spending trend
- ✅ REST API endpoint `/api/chart_data` for chart data
- ✅ Responsive, mobile-friendly UI

## 🗄️ Database Schema
```sql
users    (id, username, password, budget)
expenses (id, user_id, title, amount, category, date, note)
```
