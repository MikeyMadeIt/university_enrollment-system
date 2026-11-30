
import tkinter as tk

from .pages.records_page import RecordsPage
from .components.header import Header
from .components.sidebar import Sidebar
from .components.watermark import add_watermark
from .pages.dashboard import Dashboard
from .pages.students_page import StudentsPage
from .pages.courses_page import CoursesPage
from .pages.enrollments_page import EnrollmentsPage
from .pages.reports_page import ReportsPage
from .theme import configure_styles, polish_controls


class MainWindow:

    def __init__(self, root, student_service, course_service, enrollment_service,
                 report_service=None):
        self.root = root
        self.student_service = student_service
        self.course_service = course_service
        self.enrollment_service = enrollment_service
        self.report_service = report_service

        self.root.title("QCU Registrar Enrollment and Course Registration System")
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        self.root.geometry(f"{min(1280, screen_width - 40)}x{min(800, screen_height - 60)}")
        self.root.minsize(720, 480)

        self.root.configure(bg="#F1F3F5")
        configure_styles(self.root)

        self.build_layout()

    def build_layout(self):

        #header
        self.header = Header(self.root)
        self.header.pack(fill="x")

        self.body = tk.Frame(
            self.root,
            bg="#F1F3F5"
        )
        self.body.pack(
            fill="both",
            expand=True
        )

        #sidebar
        self.sidebar = Sidebar(
            self.body,
            self.show_page
        )
        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.page_container = tk.Frame(
            self.body,
            bg="#F1F3F5"
        )
        self.page_container.pack(
            side="left",
            fill="both",
            expand=True
        )

        #Default page
        self.sidebar.set_active("Dashboard")
        self.show_page("Dashboard")

    def show_page(self, page_name):
        self.current_page = page_name

        # Clear previous page
        for widget in self.page_container.winfo_children():
            widget.destroy()

        if page_name == "Dashboard":
            page = Dashboard(self.page_container, self.student_service, self.course_service,
                             self.enrollment_service)
            # The dashboard's outer frame is covered by its scroll canvas, so
            # place the watermark in the actual scrollable content surface.
            watermark_parent = page.content

        elif page_name == "Students":
            page = StudentsPage(self.page_container, self.student_service,
                                self.enrollment_service, self.course_service)
            watermark_parent = page.frame

        elif page_name == "Courses":
            page = CoursesPage(self.page_container, self.course_service,
                               self.enrollment_service, self.student_service)
            watermark_parent = page.frame

        elif page_name == "Enrollments":
            page = EnrollmentsPage(self.page_container, self.student_service,
                                   self.course_service, self.enrollment_service)
            watermark_parent = page.frame

        elif page_name == "Records":
            page = RecordsPage(self.page_container, self.enrollment_service,
                               self.student_service, self.course_service)
            watermark_parent = page.frame

        elif page_name == "Reports":
            page = ReportsPage(self.page_container, self.report_service,
                               self.course_service, self.enrollment_service,
                               self.student_service)
            watermark_parent = page.frame

        add_watermark(watermark_parent)
        polish_controls(self.page_container)
