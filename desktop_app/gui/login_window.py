# desktop_app/gui/login_window.py
from PyQt5 import QtWidgets
import requests
from gui.admin_dashboard import AdminDashboard
from gui.lecturer_dashboard import LecturerDashboard
from gui.student_dashboard import StudentDashboard

BACKEND = "http://127.0.0.1:5000"


class LoginWindow(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("SATSystem - Login")
        self.setFixedSize(350, 180)

        layout = QtWidgets.QVBoxLayout()
        form = QtWidgets.QFormLayout()

        self.username_edit = QtWidgets.QLineEdit()
        self.password_edit = QtWidgets.QLineEdit()
        self.password_edit.setEchoMode(QtWidgets.QLineEdit.Password)

        form.addRow("Username:", self.username_edit)
        form.addRow("Password:", self.password_edit)

        self.login_btn = QtWidgets.QPushButton("Login")
        self.login_btn.clicked.connect(self.do_login)
        self.status_label = QtWidgets.QLabel("")

        layout.addLayout(form)
        layout.addWidget(self.login_btn)
        layout.addWidget(self.status_label)
        self.setLayout(layout)

    def do_login(self):
        u = self.username_edit.text().strip()
        p = self.password_edit.text().strip()
        if not u or not p:
            self.status_label.setText("Please enter username and password")
            return

        try:
            resp = requests.post(
                f"{BACKEND}/api/auth/login",
                json={"username": u, "password": p},
                timeout=6
            )
            data = resp.json()

            if resp.status_code == 200 and "access_token" in data:
                token = data["access_token"]
                role = data.get("role")

                if role == "admin":
                    self.accept()
                    self.dashboard = AdminDashboard(token)
                    self.dashboard.show()

                elif role == "lecturer":
                    self.accept()
                    self.dashboard = LecturerDashboard(token)
                    self.dashboard.show()

                elif role == "student":
                    matric_no = data.get("matric_no")  # ✅ Pass matric_no
                    self.accept()
                    self.dashboard = StudentDashboard(token, matric_no)
                    self.dashboard.show()

                else:
                    self.status_label.setText("Unknown role. Contact admin.")
            else:
                self.status_label.setText(data.get("error", "Login failed"))
        except Exception as e:
            self.status_label.setText(f"Error: {e}")