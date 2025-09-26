from flask import Flask, jsonify
from backend.config import Config
from backend.extensions import db, jwt

# Import models
from backend.models import User, Student, Lecturer, Course, Attendance

# Import routes
from backend.routes.auth_routes import auth_bp
from backend.routes.student_routes import student_bp
from backend.routes.attendance_routes import attendance_bp
from backend.routes.report_routes import report_bp
from backend.routes.courses_route import courses_bp
from backend.routes.qr_routes import qr_bp
from backend.routes.web_routes import web_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(courses_bp)
    app.register_blueprint(qr_bp)
    app.register_blueprint(web_bp)

    # Test route
    @app.route("/")
    def home():
        return jsonify({"message": "Student Attendance Tracking System API running ✅"})

    return app

if __name__ == "__main__":
    app = create_app()

    with app.app_context():
        # Create all tables if they don’t exist
        db.create_all()

    # Run Flask server
    app.run(debug=True)