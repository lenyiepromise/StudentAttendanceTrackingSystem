# desktop_app/gui/student_dashboard.py
import requests
from PyQt5 import QtWidgets, QtCore

BACKEND = "http://127.0.0.1:5000"


class StudentDashboard(QtWidgets.QMainWindow):
    def __init__(self, token, matric_no):
        super().__init__()
        self.token = token
        self.matric_no = matric_no
        self.setWindowTitle("Student Dashboard - SATSystem")
        self.setGeometry(250, 250, 750, 480)

        self.central = QtWidgets.QWidget()
        self.setCentralWidget(self.central)
        layout = QtWidgets.QVBoxLayout(self.central)

        # Student info
        self.info_label = QtWidgets.QLabel(f"Welcome, {self.matric_no}")
        layout.addWidget(self.info_label)

        # Buttons
        self.view_btn = QtWidgets.QPushButton("View My Attendance")
        self.view_btn.clicked.connect(self.load_my_attendance)
        layout.addWidget(self.view_btn)

        # Table
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(
            ["Date", "Course", "Lecturer", "Status"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        layout.addWidget(self.table)

        # Percentage summary
        self.percent_label = QtWidgets.QLabel("Attendance %: N/A")
        layout.addWidget(self.percent_label)

        # Status bar
        self.status = QtWidgets.QLabel("")
        layout.addWidget(self.status)

    def load_my_attendance(self):
        """Fetch student's attendance report"""
        try:
            resp = requests.get(
                f"{BACKEND}/api/reports/student/{self.matric_no}",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=6,
            )
            data = resp.json()
            if resp.status_code == 200:
                # Update table
                records = data.get("attendance_records", [])
                self.table.setRowCount(len(records))
                for i, r in enumerate(records):
                    self.table.setItem(i, 0, QtWidgets.QTableWidgetItem(r["date"]))
                    self.table.setItem(i, 1, QtWidgets.QTableWidgetItem(r["course_code"]))
                    self.table.setItem(i, 2, QtWidgets.QTableWidgetItem(r["lecturer"]))
                    self.table.setItem(i, 3, QtWidgets.QTableWidgetItem(r["status"]))

                # Update percentage
                percent = data.get("attendance_percentage", "N/A")
                self.percent_label.setText(f"Attendance %: {percent}")
                self.status.setText("Attendance report loaded ✅")
            else:
                self.status.setText(data.get("error", "Failed to fetch report"))
        except Exception as e:
            self.status.setText(f"Error: {e}")