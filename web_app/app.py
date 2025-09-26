# web_app/app.py
from flask import Flask, render_template, request, redirect, url_for, session, flash
import requests

BACKEND = "http://127.0.0.1:5000"
app = Flask(__name__)
app.secret_key = "websecret123"  # change for production

@app.route("/", methods=["GET"])
def index():
    if session.get("token"):
        return redirect(url_for("dashboard"))
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")
    try:
        r = requests.post(f"{BACKEND}/api/auth/login", json={"username": username, "password": password}, timeout=6)
        if r.status_code == 200:
            data = r.json()
            session["token"] = data["access_token"]
            session["role"] = data.get("role")
            return redirect(url_for("dashboard"))
        else:
            flash(r.json().get("error", "Login failed"))
    except Exception as e:
        flash(str(e))
    return redirect(url_for("index"))

@app.route("/dashboard")
def dashboard():
    token = session.get("token")
    if not token:
        return redirect(url_for("index"))
    return render_template("dashboard.html", role=session.get("role"))

@app.route("/student_report", methods=["POST"])
def student_report():
    token = session.get("token")
    matric_no = request.form.get("matric_no")
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(f"{BACKEND}/api/reports/student/{matric_no}", headers=headers)
    if r.status_code == 200:
        return render_template("dashboard.html", role=session.get("role"), student_report=r.json())
    else:
        flash(r.text)
        return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(port=8000, debug=True)