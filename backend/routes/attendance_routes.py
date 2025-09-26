# backend/routes/attendance_routes.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import date, datetime
from backend.extensions import db
from backend.models import Student, Course, Attendance

attendance_bp = Blueprint("attendance", __name__, url_prefix="/api/attendance")


@attendance_bp.route("/mark", methods=["POST"])
@jwt_required()
def mark_attendance():
    """Mark attendance when a QR code is scanned."""
    identity = get_jwt_identity()
    role = identity.get("role")

    if role not in ["lecturer", "admin"]:
        return jsonify({"error": "Only lecturers or admins can mark attendance"}), 403

    data = request.get_json()
    matric_no = data.get("matric_no")
    course_code = data.get("course_code")

    if not matric_no or not course_code:
        return jsonify({"error": "matric_no and course_code are required"}), 400

    student = Student.query.filter_by(matric_no=matric_no).first()
    course = Course.query.filter_by(course_code=course_code).first()

    if not student:
        return jsonify({"error": "Student not found"}), 404
    if not course:
        return jsonify({"error": "Course not found"}), 404

    today = date.today()

    # ✅ Check for duplicate attendance (same student, course, and day)
    existing = Attendance.query.filter_by(
        student_id=student.id,
        course_id=course.id,
        date=today
    ).first()

    if existing:
        return jsonify({
            "message": "Attendance already marked for today",
            "student": student.name,
            "matric_no": student.matric_no,
            "course": course.course_name,
            "status": existing.status
        }), 200

    # If not exists, create new record
    record = Attendance(
        student_id=student.id,
        course_id=course.id,
        date=today,
        time=datetime.now().time(),
        status="present"
    )
    db.session.add(record)
    db.session.commit()

    return jsonify({
        "message": "Attendance marked successfully",
        "student": student.name,
        "matric_no": student.matric_no,
        "course": course.course_name,
        "status": record.status
    }), 201