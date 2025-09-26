import os
import qrcode
from backend.app import create_app, db
from backend.models import Student

# Folder to save QR codes
QR_FOLDER = os.path.join(os.getcwd(), "qr_codes")
os.makedirs(QR_FOLDER, exist_ok=True)

def safe_filename(matric_no: str) -> str:
    """Replace invalid characters in matric_no for safe file saving."""
    return matric_no.replace("/", "_").replace("\\", "_")

def generate_qr_for_students():
    app = create_app()
    with app.app_context():
        students = Student.query.all()
        for student in students:
            data = {"matric_no": student.matric_no}
            img = qrcode.make(data)

            # Sanitize matric_no for file name
            filename = f"{safe_filename(student.matric_no)}.png"
            file_path = os.path.join(QR_FOLDER, filename)
            img.save(file_path)

            # Save file path in database
            student.qr_code_path = file_path
            print(f"✅ Generated QR for {student.name} ({student.matric_no}) → {filename}")

        db.session.commit()
        print("🎉 All QR codes generated and saved.")

if __name__ == "__main__":
    generate_qr_for_students()