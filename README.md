# Lead Allocation Flask App

Simple Flask application demonstrating lead management and automated allocation to sales reps.

Features:
- Add leads and sales reps
- Automatic allocation (least-loaded rep)
- View leads and reps
- SQLite database using SQLAlchemy

Run:
1. Create virtualenv, install requirements:
   python -m venv venv
   source venv/bin/activate   # or venv\Scripts\activate on Windows
   pip install -r requirements.txt

2. Initialize DB and run:
   flask db_create
   flask run

Project structure:
- app.py (Flask entry)
- models.py (SQLAlchemy models)
- routes.py (Flask routes / allocation logic)
- templates/ (Jinja2 templates)
- static/ (CSS)
- requirements.txt
- README.md
