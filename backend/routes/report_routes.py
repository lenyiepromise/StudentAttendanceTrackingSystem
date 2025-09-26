# backend/routes/report_routes.py
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.extensions import db
from backend.models import Attendance, Course, Student
from sqlalchemy import func

report_bp = Blueprint("report", __name__, url_prefix="/api/reports")


@report_bp.route("/course/<course_code>", methods=["GET"])
@jwt_required()
def course_report(course_code):
    """Attendance summary for a course (lecturers & admins only)."""
    identity = get_jwt_identity()
    role = identity.get("role")

    if role not in ["lecturer", "admin"]:
        return jsonify({"error": "Unauthorized"}), 403

    course = Course.query.filter_by(course_code=course_code).first()
    if not course:
        return jsonify({"error": "Course not found"}), 404

    # Get all students in this course (assuming many-to-many relationship handled elsewhere)
    attendances = (
        db.session.query(
            Student.matric_no,
            Student.name,
            func.count(Attendance.id).label("present_count")
        )
        .join(Attendance, Student.id == Attendance.student_id)
        .filter(Attendance.course_id == course.id)
        .group_by(Student.id)
        .all()
    )

    total_classes = (
        db.session.query(func.count(func.distinct(Attendance.date)))
        .filter(Attendance.course_id == course.id)
        .scalar()
    )

    students_data = []
    for matric_no, name, present_count in attendances:
        percentage = (
            (present_count / total_classes) * 100 if total_classes > 0 else 0
        )
        students_data.append({
            "matric_no": matric_no,
            "name": name,
            "present_count": present_count,
            "attendance_percentage": round(percentage, 2)
        })

    return jsonify({
        "course": course.course_name,
        "course_code": course.course_code,
        "total_classes": total_classes,
        "students": students_data
    })


@report_bp.route("/student/<matric_no>", methods=["GET"])
@jwt_required()
def student_report(matric_no):
    """Attendance history & percentage for a student."""
    identity = get_jwt_identity()
    role = identity.get("role")

    if role not in ["student", "lecturer", "admin"]:
        return jsonify({"error": "Unauthorized"}), 403

    student = Student.query.filter_by(matric_no=matric_no).first()
    if not student:
        return jsonify({"error": "Student not found"}), 404

    # Group attendance per course
    course_attendance = (
        db.session.query(
            Course.course_code,
            Course.course_name,
            func.count(Attendance.id).label("present_count"),
            func.count(func.distinct(Attendance.date)).label("class_days")
        )
        .join(Attendance, Course.id == Attendance.course_id)
        .filter(Attendance.student_id == student.id)
        .group_by(Course.id)
        .all()
    )

    courses_data = []
    for course_code, course_name, present_count, class_days in course_attendance:
        percentage = (
            (present_count / class_days) * 100 if class_days > 0 else 0
        )
        courses_data.append({
            "course_code": course_code,
            "course_name": course_name,
            "present_count": present_count,
            "attendance_percentage": round(percentage, 2)
        })

    return jsonify({
        "student": {
            "name": student.name,
            "matric_no": student.matric_no
        },
        "courses": courses_data
    })