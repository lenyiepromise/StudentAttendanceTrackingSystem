# seed_courses.py
import os
import sys
from backend.app import create_app
from backend.extensions import db
from backend.models import User, Lecturer, Course

def main():
    app = create_app()
    with app.app_context():
        # Example lecturer lookup
        lecturer_user = User.query.filter_by(username="lecturer1").first()
        if not lecturer_user:
            print("⚠️ Lecturer user 'lecturer1' not found. Please seed users first.")
            return

        lecturer = Lecturer.query.filter_by(user_id=lecturer_user.id).first()
        if not lecturer:
            print("⚠️ Lecturer profile not found for lecturer1.")
            return

        # Example courses
        courses = [
            {"course_code": "CSC401", "course_name": "Advanced Database Systems"},
            {"course_code": "CSC402", "course_name": "Artificial Intelligence Fundamentals"},
            {"course_code": "CSC403", "course_name": "Computer Networks"}
        ]

        for c in courses:
            if not Course.query.filter_by(course_code=c["course_code"]).first():
                course = Course(
                    course_code=c["course_code"],
                    course_name=c["course_name"],
                    lecturer_id=lecturer.id
                )
                db.session.add(course)
                print(f"✅ Added course {c['course_code']} - {c['course_name']}")
            else:
                print(f"⏩ Course {c['course_code']} already exists, skipping.")

        db.session.commit()
        print("🎉 Seeding courses complete.")

if __name__ == "__main__":
    main()