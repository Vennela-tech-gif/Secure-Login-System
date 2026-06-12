from flask import Flask, render_template, request, redirect, session
from flask_bcrypt import Bcrypt
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

bcrypt = Bcrypt(app)

conn = sqlite3.connect("users.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY,
username TEXT UNIQUE,
password TEXT
)
""")

@app.route("/")

def login():
    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])

def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        hashed = bcrypt.generate_password_hash(password).decode()

        cur.execute(
            "INSERT INTO users(username,password) VALUES(?,?)",
            (username, hashed)
        )

        conn.commit()

        return redirect("/")

    return render_template("register.html")

@app.route("/login", methods=["POST"])

def user_login():
    username = request.form["username"]
    password = request.form["password"]

    cur.execute(
        "SELECT password FROM users WHERE username=?",
        (username,)
    )

    user = cur.fetchone()

    if user and bcrypt.check_password_hash(
        user[0],
        password
    ):
        session["user"] = username
        return redirect("/dashboard")

    return "Invalid login"

@app.route("/dashboard")

def dashboard():

    if "user" not in session:
        return redirect("/")

    return render_template(
        "dashboard.html",
        user=session["user"]
    )

@app.route("/logout")

def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)