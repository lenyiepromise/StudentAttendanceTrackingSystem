# desktop_app/gui/lecturer_dashboard.py
import requests
from PyQt5 import QtWidgets, QtCore

BACKEND = "http://127.0.0.1:5000"


class LecturerDashboard(QtWidgets.QMainWindow):
    def __init__(self, token):
        super().__init__()
        self.token = token
        self.setWindowTitle("Lecturer Dashboard - SATSystem")
        self.setGeometry(200, 200, 800, 500)

        self.central = QtWidgets.QWidget()
        self.setCentralWidget(self.central)
        layout = QtWidgets.QVBoxLayout(self.central)

        # Dropdown for courses
        self.course_combo = QtWidgets.QComboBox()
        layout.addWidget(QtWidgets.QLabel("Select Course:"))
        layout.addWidget(self.course_combo)

        # Load courses button
        self.load_courses_btn = QtWidgets.QPushButton("Load My Courses")
        self.load_courses_btn.clicked.connect(self.load_courses)
        layout.addWidget(self.load_courses_btn)

        # Generate report button
        self.report_btn = QtWidgets.QPushButton("View Attendance Report")
        self.report_btn.clicked.connect(self.load_report)
        layout.addWidget(self.report_btn)

        # Table for attendance
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(
            ["Matric No", "Name", "Present Count", "Attendance %"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        layout.addWidget(self.table)

        # Status bar
        self.status = QtWidgets.QLabel("")
        layout.addWidget(self.status)

    def load_courses(self):
        """Fetch courses assigned to this lecturer"""
        try:
            resp = requests.get(
                f"{BACKEND}/api/courses",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=6,
            )
            if resp.status_code == 200:
                courses = resp.json().get("courses", [])
                self.course_combo.clear()
                for c in courses:
                    self.course_combo.addItem(f"{c['course_code']} - {c['course_name']}")
                self.status.setText("Courses loaded ✅")
            else:
                self.status.setText("Failed to load courses")
        except Exception as e:
            self.status.setText(f"Error: {e}")

    def load_report(self):
        """Fetch attendance report for selected course"""
        if self.course_combo.count() == 0:
            self.status.setText("Please load courses first")
            return

        selected = self.course_combo.currentText().split(" - ")[0]
        try:
            resp = requests.get(
                f"{BACKEND}/api/reports/course/{selected}",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=6,
            )
            data = resp.json()
            if resp.status_code == 200:
                students = data.get("students", [])
                self.table.setRowCount(len(students))
                for i, s in enumerate(students):
                    self.table.setItem(i, 0, QtWidgets.QTableWidgetItem(s["matric_no"]))
                    self.table.setItem(i, 1, QtWidgets.QTableWidgetItem(s["name"]))
                    self.table.setItem(i, 2, QtWidgets.QTableWidgetItem(str(s["present_count"])))
                    self.table.setItem(i, 3, QtWidgets.QTableWidgetItem(str(s["attendance_percentage"])))
                self.status.setText(f"Report loaded for {data['course_code']}")
            else:
                self.status.setText(data.get("error", "Failed to fetch report"))
        except Exception as e:
            self.status.setText(f"Error: {e}")