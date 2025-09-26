from backend.extensions import db
from backend.models import User, Student, Lecturer, Course
from backend.utils.security import hash_password
from backend.app import create_app

def main():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        # --- Admin ---
        admin = User(username="admin1", password_hash=hash_password("admin123"), role="admin")
        db.session.add(admin)

        # --- Lecturer 1 ---
        lecturer_user1 = User(username="lecturer1", password_hash=hash_password("lect123"), role="lecturer")
        db.session.add(lecturer_user1)
        db.session.flush()
        lecturer1 = Lecturer(user_id=lecturer_user1.id, name="Dr. Smith")
        db.session.add(lecturer1)

        # --- Lecturer 2 ---
        lecturer_user2 = User(username="lecturer2", password_hash=hash_password("lect234"), role="lecturer")
        db.session.add(lecturer_user2)
        db.session.flush()
        lecturer2 = Lecturer(user_id=lecturer_user2.id, name="Prof. Johnson")
        db.session.add(lecturer2)

        # --- Students ---
        students_data = [
            ("student1", "stud123", "U2021/123456", "John Doe", "Computer Science", "400"),
            ("student2", "stud234", "U2021/123457", "Jane Doe", "Computer Science", "400"),
            ("student3", "stud345", "U2021/123458", "Mike Brown", "Information Systems", "300"),
            ("student4", "stud456", "U2021/123459", "Sarah Lee", "Computer Engineering", "200"),
        ]

        for uname, pwd, matric, name, dept, level in students_data:
            user = User(username=uname, password_hash=hash_password(pwd), role="student")
            db.session.add(user)
            db.session.flush()
            student = Student(
                user_id=user.id,
                matric_no=matric,
                name=name,
                dept=dept,
                level=level
            )
            db.session.add(student)

        # --- Courses ---
        course1 = Course(course_code="CSC401", course_name="Advanced Database Systems", lecturer_id=lecturer1.id)
        course2 = Course(course_code="CSC402", course_name="Machine Learning", lecturer_id=lecturer2.id)
        db.session.add_all([course1, course2])

        db.session.commit()
        print("✅ Seeded admin, 2 lecturers, 4 students, and 2 courses.")

if __name__ == "__main__":
    main()