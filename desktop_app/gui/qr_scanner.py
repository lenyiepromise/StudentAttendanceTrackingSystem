# desktop_app/gui/qr_scanner.py
import cv2
import requests
from pyzbar.pyzbar import decode
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton, QMessageBox
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap

API_URL = "http://127.0.0.1:5000/api/attendance/mark"

class QRScanner(QWidget):
    def __init__(self, token, course_code):
        super().__init__()
        self.token = token
        self.course_code = course_code

        self.setWindowTitle("QR Code Scanner - Attendance")
        self.setGeometry(150, 150, 800, 600)

        layout = QVBoxLayout()
        self.label = QLabel("Camera feed here")
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)

        self.btn_stop = QPushButton("Stop Camera")
        self.btn_stop.clicked.connect(self.stop_camera)
        layout.addWidget(self.btn_stop)

        self.setLayout(layout)

        # Start webcam
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.label.setText("❌ Webcam not available")
            return

        # Timer for frame updates
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

        self.scanned = set()

    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        # Detect QR codes
        decoded_objects = decode(frame)
        for obj in decoded_objects:
            qr_data = obj.data.decode("utf-8")

            if qr_data not in self.scanned:
                self.scanned.add(qr_data)
                self.mark_attendance(qr_data)

            (x, y, w, h) = obj.rect
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        # Convert frame to Qt image
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        self.label.setPixmap(QPixmap.fromImage(qimg))

    def mark_attendance(self, matric_no):
        """Send attendance to backend API"""
        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            payload = {"matric_no": matric_no, "course_code": self.course_code}
            res = requests.post(API_URL, json=payload, headers=headers)

            if res.status_code == 200:
                msg = f"✅ Attendance marked for {matric_no}"
            else:
                msg = f"❌ Error: {res.json().get('error', res.text)}"

            QMessageBox.information(self, "Attendance", msg)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Request failed: {e}")

    def stop_camera(self):
        self.timer.stop()
        if self.cap.isOpened():
            self.cap.release()
        self.close()