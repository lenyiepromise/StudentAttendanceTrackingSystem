# desktop_app/gui/admin_dashboard.py
import requests
from PyQt5 import QtWidgets, QtCore

BACKEND = "http://127.0.0.1:5000"


class AdminDashboard(QtWidgets.QMainWindow):
    def __init__(self, token):
        super().__init__()
        self.token = token
        self.setWindowTitle("Admin Dashboard - SATSystem")
        self.setGeometry(200, 200, 850, 520)

        self.central = QtWidgets.QWidget()
        self.setCentralWidget(self.central)
        layout = QtWidgets.QVBoxLayout(self.central)

        # Buttons
        hbox = QtWidgets.QHBoxLayout()
        self.students_btn = QtWidgets.QPushButton("View All Students")
        self.students_btn.clicked.connect(self.load_students)
        hbox.addWidget(self.students_btn)

        self.lecturers_btn = QtWidgets.QPushButton("View All Lecturers")
        self.lecturers_btn.clicked.connect(self.load_lecturers)
        hbox.addWidget(self.lecturers_btn)

        self.courses_btn = QtWidgets.QPushButton("View All Courses")
        self.courses_btn.clicked.connect(self.load_courses)
        hbox.addWidget(self.courses_btn)

        self.reports_btn = QtWidgets.QPushButton("View Attendance Reports")
        self.reports_btn.clicked.connect(self.load_reports)
        hbox.addWidget(self.reports_btn)

        layout.addLayout(hbox)

        # Table
        self.table = QtWidgets.QTableWidget()
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        layout.addWidget(self.table)

        # Status bar
        self.status = QtWidgets.QLabel("Ready")
        layout.addWidget(self.status)

    def load_students(self):
        try:
            resp = requests.get(
                f"{BACKEND}/api/students",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=6,
            )
            data = resp.json()
            if resp.status_code == 200:
                students = data.get("students", [])
                self.table.setColumnCount(4)
                self.table.setHorizontalHeaderLabels(
                    ["Matric No", "Name", "Department", "Level"]
                )
                self.table.setRowCount(len(students))
                for i, s in enumerate(students):
                    self.table.setItem(i, 0, QtWidgets.QTableWidgetItem(s["matric_no"]))
                    self.table.setItem(i, 1, QtWidgets.QTableWidgetItem(s["name"]))
                    self.table.setItem(i, 2, QtWidgets.QTableWidgetItem(s.get("dept", "")))
                    self.table.setItem(i, 3, QtWidgets.QTableWidgetItem(str(s.get("level", ""))))
                self.status.setText("Loaded all students ✅")
            else:
                self.status.setText(data.get("error", "Failed to fetch students"))
        except Exception as e:
            self.status.setText(f"Error: {e}")

    def load_lecturers(self):
        try:
            resp = requests.get(
                f"{BACKEND}/api/lecturers",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=6,
            )
            data = resp.json()
            if resp.status_code == 200:
                lecturers = data.get("lecturers", [])
                self.table.setColumnCount(3)
                self.table.setHorizontalHeaderLabels(["Name", "Email", "Department"])
                self.table.setRowCount(len(lecturers))
                for i, l in enumerate(lecturers):
                    self.table.setItem(i, 0, QtWidgets.QTableWidgetItem(l["name"]))
                    self.table.setItem(i, 1, QtWidgets.QTableWidgetItem(l["email"]))
                    self.table.setItem(i, 2, QtWidgets.QTableWidgetItem(l.get("dept", "")))
                self.status.setText("Loaded all lecturers ✅")
            else:
                self.status.setText(data.get("error", "Failed to fetch lecturers"))
        except Exception as e:
            self.status.setText(f"Error: {e}")

    def load_courses(self):
        try:
            resp = requests.get(
                f"{BACKEND}/api/courses",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=6,
            )
            data = resp.json()
            if resp.status_code == 200:
                courses = data.get("courses", [])
                self.table.setColumnCount(3)
                self.table.setHorizontalHeaderLabels(["Course Code", "Course Name", "Lecturer"])
                self.table.setRowCount(len(courses))
                for i, c in enumerate(courses):
                    self.table.setItem(i, 0, QtWidgets.QTableWidgetItem(c["course_code"]))
                    self.table.setItem(i, 1, QtWidgets.QTableWidgetItem(c["course_name"]))
                    self.table.setItem(i, 2, QtWidgets.QTableWidgetItem(c.get("lecturer", "")))
                self.status.setText("Loaded all courses ✅")
            else:
                self.status.setText(data.get("error", "Failed to fetch courses"))
        except Exception as e:
            self.status.setText(f"Error: {e}")

    def load_reports(self):
        try:
            resp = requests.get(
                f"{BACKEND}/api/reports/summary",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=6,
            )
            data = resp.json()
            if resp.status_code == 200:
                reports = data.get("attendance_summary", {})
                self.table.setColumnCount(4)
                self.table.setHorizontalHeaderLabels(
                    ["Matric No", "Name", "Present", "Attendance %"]
                )
                self.table.setRowCount(len(reports))
                for i, (matric, r) in enumerate(reports.items()):
                    self.table.setItem(i, 0, QtWidgets.QTableWidgetItem(matric))
                    self.table.setItem(i, 1, QtWidgets.QTableWidgetItem(r["name"]))
                    self.table.setItem(i, 2, QtWidgets.QTableWidgetItem(str(r["present"])))
                    self.table.setItem(i, 3, QtWidgets.QTableWidgetItem(str(r["attendance_percentage"])))
                self.status.setText("Loaded attendance reports ✅")
            else:
                self.status.setText(data.get("error", "Failed to fetch reports"))
        except Exception as e:
            self.status.setText(f"Error: {e}")