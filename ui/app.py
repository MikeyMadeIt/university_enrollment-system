import tkinter as tk
from pathlib import Path

from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.report_service import ReportService
from services.student_service import StudentService
from storage.json_storage import JsonStorage
from .main_window import MainWindow


def main():
    root = tk.Tk()
    data_dir = Path(__file__).resolve().parents[1] / "data"
    storage = JsonStorage(str(data_dir))
    students = StudentService(storage)
    courses = CourseService(storage)
    enrollments = EnrollmentService(storage, students, courses)
    reports = ReportService(students, courses, enrollments)
    app = MainWindow(root, students, courses, enrollments, reports)

    root.mainloop()


if __name__ == "__main__":
    main()
