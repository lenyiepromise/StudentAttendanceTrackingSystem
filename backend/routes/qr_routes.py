# backend/routes/qr_routes.py
import os
from flask import Blueprint, send_file, jsonify
from backend.models import Student

qr_bp = Blueprint("qr", __name__, url_prefix="/api/qr")

@qr_bp.route("/<matric_no>", methods=["GET"])
def get_qr_code(matric_no):
    student = Student.query.filter_by(matric_no=matric_no).first()
    if not student:
        return jsonify({"error": "Student not found"}), 404

    if not student.qr_code_path or not os.path.exists(student.qr_code_path):
        return jsonify({"error": "QR code not generated"}), 404

    return send_file(student.qr_code_path, mimetype="image/png", as_attachment=True)