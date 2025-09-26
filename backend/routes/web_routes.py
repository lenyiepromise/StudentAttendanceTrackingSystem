from flask import Blueprint, render_template, request, redirect, url_for, session
import requests

web_bp = Blueprint("web", __name__, url_prefix="/web")

BACKEND_API = "http://127.0.0.1:5000/api"

# Enable session secret in config.py
# app.secret_key = Config.SECRET_KEY


@web_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        try:
            resp = requests.post(f"{BACKEND_API}/auth/login", json={
                "username": username, "password": password
            })
            data = resp.json()
            if resp.status_code == 200 and "access_token" in data:
                session["token"] = data["access_token"]
                session["role"] = data["role"]
                session["username"] = username
                session["matric_no"] = data.get("matric_no")
                return redirect(url_for("web.dashboard"))
            else:
                return render_template("login.html", error=data.get("error", "Login failed"))
        except Exception as e:
            return render_template("login.html", error=str(e))

    return render_template("login.html")


@web_bp.route("/dashboard")
def dashboard():
    if "token" not in session:
        return redirect(url_for("web.login"))

    role = session.get("role")
    token = session.get("token")
    username = session.get("username")
    matric_no = session.get("matric_no")

    user = {"username": username, "matric_no": matric_no}

    if role == "student":
        return render_template("dashboard_student.html", user=user, token=token)
    elif role == "lecturer":
        return render_template("dashboard_lecturer.html", user=user, token=token)
    elif role == "admin":
        return render_template("dashboard_admin.html", user=user, token=token)
    else:
        return "Unknown role", 403


@web_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("web.login"))