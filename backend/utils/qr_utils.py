# backend/utils/qr_utils.py
import os
import qrcode
from backend.extensions import db
from backend.models import Student

QR_FOLDER = os.path.join(os.path.dirname(__file__), "..", "qr_codes")
os.makedirs(QR_FOLDER, exist_ok=True)

def generate_qr_for_student(student: Student):
    """Generate a QR code for a student and save to disk."""
    safe_matric = student.matric_no.replace("/", "_")
    file_path = os.path.join(QR_FOLDER, f"{safe_matric}.png")

    # Encode JSON-like payload for flexibility
    qr_data = {"matric_no": student.matric_no}
    img = qrcode.make(qr_data)
    img.save(file_path)

    # Save path in DB
    student.qr_code_path = file_path
    db.session.commit()

    return file_path