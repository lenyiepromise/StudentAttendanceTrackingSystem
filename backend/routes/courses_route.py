# backend/routes/courses_route.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.extensions import db
from backend.models import User, Lecturer, Course

courses_bp = Blueprint("courses", __name__, url_prefix="/api/courses")


# ------------------------
# 1. Get all courses (Admin only)
# ------------------------
@courses_bp.route("/", methods=["GET"])
@jwt_required()
def get_all_courses():
    identity = get_jwt_identity()
    if identity.get("role") != "admin":
        return jsonify({"error": "Only admins can view all courses"}), 403

    courses = Course.query.all()
    result = [
        {"course_code": c.course_code, "course_name": c.course_name, "lecturer_id": c.lecturer_id}
        for c in courses
    ]
    return jsonify(result)


# ------------------------
# 2. Create a new course (Admin only)
# ------------------------
@courses_bp.route("/", methods=["POST"])
@jwt_required()
def create_course():
    identity = get_jwt_identity()
    if identity.get("role") != "admin":
        return jsonify({"error": "Only admins can create courses"}), 403

    data = request.get_json()
    code = data.get("course_code")
    name = data.get("course_name")
    lecturer_id = data.get("lecturer_id")

    if not code or not name or not lecturer_id:
        return jsonify({"error": "course_code, course_name, lecturer_id required"}), 400

    if Course.query.filter_by(course_code=code).first():
        return jsonify({"error": "Course code already exists"}), 400

    course = Course(course_code=code, course_name=name, lecturer_id=lecturer_id)
    db.session.add(course)
    db.session.commit()

    return jsonify({"message": "Course created", "course_code": code}), 201


# ------------------------
# 3. Get courses for logged-in lecturer
# ------------------------
@courses_bp.route("/my_courses", methods=["GET"])
@jwt_required()
def my_courses():
    """Return all courses assigned to the logged-in lecturer"""
    identity = get_jwt_identity()
    user_id = identity.get("id")
    role = identity.get("role")

    if role != "lecturer":
        return jsonify({"error": "Only lecturers can view their courses"}), 403

    lecturer = Lecturer.query.filter_by(user_id=user_id).first()
    if not lecturer:
        return jsonify({"error": "Lecturer profile not found"}), 404

    courses = Course.query.filter_by(lecturer_id=lecturer.id).all()
    result = [{"course_code": c.course_code, "course_name": c.course_name} for c in courses]

    return jsonify({"lecturer": lecturer.name, "courses": result})