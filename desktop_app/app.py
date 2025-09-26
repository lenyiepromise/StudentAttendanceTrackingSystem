import sys
import requests
from PyQt5 import QtWidgets

# Import dashboards
from gui.admin_dashboard import AdminDashboard
from gui.lecturer_dashboard import LecturerDashboard
from gui.student_dashboard import StudentDashboard

BACKEND = "http://127.0.0.1:5000"  # Flask backend URL


class LoginDialog(QtWidgets.QDialog):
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

        self.token = None
        self.role = None
        self.matric_no = None

    def do_login(self):
        u = self.username_edit.text().strip()
        p = self.password_edit.text().strip()
        if not u or not p:
            self.status_label.setText("Please enter username and password")
            return

        try:
            resp = requests.post(f"{BACKEND}/api/auth/login",
                                 json={"username": u, "password": p},
                                 timeout=6)
            data = resp.json()
            if resp.status_code == 200 and "access_token" in data:
                self.token = data["access_token"]
                self.role = data.get("role")
                self.matric_no = data.get("matric_no")  # now provided by backend
                self.accept()
            else:
                self.status_label.setText(data.get("error", "Login failed"))
        except Exception as e:
            self.status_label.setText(f"Error: {e}")


def run_app():
    app = QtWidgets.QApplication(sys.argv)
    login = LoginDialog()

    if login.exec_() == QtWidgets.QDialog.Accepted:
        token, role, matric_no = login.token, login.role, login.matric_no

        # Load appropriate dashboard
        if role == "admin":
            window = AdminDashboard(token)
        elif role == "lecturer":
            window = LecturerDashboard(token)
        elif role == "student":
            window = StudentDashboard(token, matric_no)
        else:
            QtWidgets.QMessageBox.critical(None, "Error", f"Unknown role: {role}")
            sys.exit(1)

        window.show()
        sys.exit(app.exec_())
    else:
        print("Login cancelled")
        sys.exit(0)


if __name__ == "__main__":
    run_app()