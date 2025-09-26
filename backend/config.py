import os

class Config:
    # Flask settings
    SECRET_KEY = os.getenv("SECRET_KEY", "mysecretkey")

    # Database settings
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+mysqlconnector://attendance_user:mypassword@localhost/student_attendance_db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT settings
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "supersecretjwtkey")
    
    #Web settings
    SECRET_KEY = "supersecretkey123"