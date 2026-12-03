from flask import Flask, render_template_string, redirect, url_for
import sqlite3

app = Flask(__name__)
DB = "team.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            is_available INTEGER DEFAULT 1
        )
    """)
    # First time mattum users add pannu
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count == 0:
        users = [
            ("Priya Sharma", "Frontend Developer", 1),
            ("Rahul Verma", "Backend Developer", 0),
            ("Anitha Kumar", "UI Designer", 1),
            ("Vikram Singh", "Project Manager", 1),
            ("Sneha Patel", "QA Tester", 0),
        ]
        conn.executemany("INSERT INTO users (name, role, is_available) VALUES (?, ?, ?)", users)
    conn.commit()
    conn.close()

init_db()

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Team Availability Tracker</title>
<style>
body { font-family: Arial; background: #f2f2f2; padding: 20px; }
h1 { text-align: center; }
.card { background: white; padding: 15px; margin: 10px auto; max-width: 500px; border-radius: 10px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 2px 5px #ccc; }
.available { border-left: 6px solid green; }
.busy { border-left: 6px solid red; opacity: 0.8; }
.badge { padding: 5px 12px; border-radius: 20px; color: white; font-size: 13px; }
.green { background: green; }
.red { background: #d32f2f; }
button { padding: 8px 15px; border: none; border-radius: 5px; cursor: pointer; background: #007bff; color: white; }
</style>
</head>
<body>
<h1>Team Availability Tracker</h1>
{% for u in users %}
<div class="card {{ 'available' if u['is_available'] else 'busy' }}">
  <div>
    <b>{{ u['name'] }}</b><br>
    <small>{{ u['role'] }}</small><br>
    <span class="badge {{ 'green' if u['is_available'] else 'red' }}">
      {{ 'AVAILABLE' if u['is_available'] else 'BUSY' }}
    </span>
  </div>
  <form action="/toggle/{{ u['id'] }}" method="POST">
    <button type="submit">
      {{ 'Mark Busy' if u['is_available'] else 'Mark Available' }}
    </button>
  </form>
</div>
{% endfor %}
</body>
</html>
"""

@app.route("/")
def home():
    conn = get_db()
    users = conn.execute("SELECT * FROM users").fetchall()
    conn.close()
    return render_template_string(HTML, users=users)

@app.route("/toggle/<int:user_id>", methods=["POST"])
def toggle(user_id):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    if user:
        new_value = 0 if user["is_available"] else 1
        conn.execute("UPDATE users SET is_available=? WHERE id=?", (new_value, user_id))
        conn.commit()
    conn.close()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(port=8002, debug=True)