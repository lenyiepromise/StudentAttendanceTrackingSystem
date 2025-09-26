from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from backend.models import User, Student
from backend.utils.security import check_password
from backend.extensions import db

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not check_password(password, user.password_hash):
        return jsonify({"error": "Invalid username or password"}), 401

    access_token = create_access_token(identity={"id": user.id, "role": user.role})

    # Add matric_no if role is student
    matric_no = None
    if user.role == "student":
        student = Student.query.filter_by(user_id=user.id).first()
        if student:
            matric_no = student.matric_no

    return jsonify({
        "access_token": access_token,
        "role": user.role,
        "matric_no": matric_no
    }), 200
