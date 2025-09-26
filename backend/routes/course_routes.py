from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from backend.models import Course
from backend.utils.security import role_required
from backend.routes.course_routes import courses_bp

courses_bp = Blueprint("courses", __name__, url_prefix="/api/courses")

@courses_bp.route("/", methods=["GET"])
@jwt_required()
@role_required(["admin", "lecturer", "student"])
def list_courses():
    courses = Course.query.all()
    result = [{"course_code": c.course_code, "course_name": c.course_name} for c in courses]
    return jsonify(result), 200
