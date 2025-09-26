import sys
import cv2
import requests
from pyzbar.pyzbar import decode
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout, QPushButton, QMessageBox
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap

API_URL = "http://127.0.0.1:5000/api/attendance/mark"
ACCESS_TOKEN = "YOUR_JWT_TOKEN_HERE"   # TODO: get this after login
COURSE_CODE = "CSC401"                 # Example: lecturer’s current course

class QRScanner(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Code Scanner - Attendance")
        self.setGeometry(100, 100, 800, 600)

        # Layout
        self.layout = QVBoxLayout()
        self.label = QLabel("Camera feed will appear here")
        self.label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.label)

        self.btn_stop = QPushButton("Stop Camera")
        self.btn_stop.clicked.connect(self.stop_camera)
        self.layout.addWidget(self.btn_stop)

        self.setLayout(self.layout)

        # OpenCV camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.label.setText("❌ Could not open webcam")
            return

        # Timer for updating frames
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

        # Track scanned codes (to avoid duplicate calls)
        self.scanned = set()

    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        # Decode QR codes
        decoded_objects = decode(frame)
        for obj in decoded_objects:
            qr_data = obj.data.decode("utf-8")

            # Only handle new QR scans
            if qr_data not in self.scanned:
                self.scanned.add(qr_data)
                self.mark_attendance(qr_data)

            # Draw rectangle around QR
            (x, y, w, h) = obj.rect
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        # Convert OpenCV image to QImage
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        self.label.setPixmap(QPixmap.fromImage(qimg))

    def mark_attendance(self, matric_no):
        """Send attendance record to backend API"""
        try:
            headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
            payload = {"matric_no": matric_no, "course_code": COURSE_CODE}
            res = requests.post(API_URL, json=payload, headers=headers)

            if res.status_code == 200:
                msg = f"✅ Attendance marked for {matric_no}"
            else:
                msg = f"❌ Failed: {res.json().get('error', res.text)}"

            # Show popup
            QMessageBox.information(self, "Attendance", msg)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Request failed: {e}")

    def stop_camera(self):
        self.timer.stop()
        if self.cap.isOpened():
            self.cap.release()
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    scanner = QRScanner()
    scanner.show()
    sys.exit(app.exec_())