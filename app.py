from flask import Flask, render_template, request, redirect, session
from werkzeug.security import check_password_hash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)  # super secure session key

# ---------- Initialize tasks database ----------
def init_db():
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS tasks
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
         name TEXT NOT NULL,
         description TEXT NOT NULL)
    ''')
    conn.commit()
    conn.close()

# ---------- Routes ----------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/projects')
def projects():
    return render_template('projects.html')

@app.route('/admin')
def admin():
    # only admin can access
    if session.get('role') != 'admin':
        return "Access Denied"
    return render_template('admin.html', email=session.get('email'))

@app.route('/log-in', methods=['GET', 'POST'])
def log_in():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=?", (username,))
        user = c.fetchone()
        conn.close()

        # user table: id | email | password | role
        if user and check_password_hash(user[2], password):
            session['email'] = user[1]
            session['role'] = user[3]
            return redirect('/admin') if user[3] == 'admin' else "Logged in as normal user"
        else:
            error = "Invalid credentials"

    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ---------- Main ----------
if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)
