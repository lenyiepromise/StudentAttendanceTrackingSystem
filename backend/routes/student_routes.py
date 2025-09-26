from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models import Student
from backend.utils.qr_utils import generate_qr_for_student

student_bp = Blueprint("students", __name__, url_prefix="/api/students")

@student_bp.route("/", methods=["POST"])
def create_student():
    data = request.get_json()
    matric_no = data.get("matric_no")
    name = data.get("name")
    dept = data.get("dept")
    level = data.get("level")

    if not matric_no or not name:
        return jsonify({"error": "Matric no and name required"}), 400

    # Prevent duplicates
    if Student.query.filter_by(matric_no=matric_no).first():
        return jsonify({"error": "Student already exists"}), 400

    student = Student(
        matric_no=matric_no,
        name=name,
        dept=dept,
        level=level
    )
    db.session.add(student)
    db.session.commit()

    # ✅ Generate QR immediately
    generate_qr_for_student(student)

    return jsonify({"message": "Student created", "matric_no": matric_no}), 201