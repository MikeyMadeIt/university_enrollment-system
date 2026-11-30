import tkinter as tk
from tkinter import ttk
from ui.components.mousewheel import CanvasMouseWheel


class Dashboard:

    def __init__(self, parent, student_service, course_service, enrollment_service):
        self.parent = parent
        self.student_service = student_service
        self.course_service = course_service
        self.enrollment_service = enrollment_service

        self.frame = tk.Frame(
            self.parent,
            bg="#F1F3F5"
        )

        self.frame.pack(fill="both", expand=True)
        self.page_canvas = tk.Canvas(self.frame, bg="#F1F3F5", highlightthickness=0)
        self.page_scrollbar = ttk.Scrollbar(self.frame, orient="vertical",
                                           command=self.page_canvas.yview)
        self.page_canvas.pack(side="left", fill="both", expand=True)
        self.page_scrollbar.pack(side="right", fill="y")
        self.page_canvas.configure(yscrollcommand=self.page_scrollbar.set)
        self.content = tk.Frame(self.page_canvas, bg="#F1F3F5")
        self.content_window = self.page_canvas.create_window(
            (0, 0), window=self.content, anchor="nw")
        self.content.bind("<Configure>", self._update_page_scroll)
        self.page_canvas.bind("<Configure>", self._resize_page_content)
        self.create_header()

        self.stats_frame = tk.Frame(
            self.content,
            bg="#F1F3F5"
        )

        self.stats_frame.pack(
            fill="x",
            padx=25,
            pady=10
        )

        students_card = self.create_stat_card(
            "Total Students",
            str(len(self.student_service.all()))
        )

        courses_card = self.create_stat_card(
            "Total Courses",
            str(len(self.course_service.all()))
        )

        enrollments_card = self.create_stat_card(
            "Total Enrollments",
            str(self.enrollment_service.count_active())
        )

        students_card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        courses_card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10
        )

        enrollments_card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(10, 0)
        )

        self.capacity_frame = tk.Frame(
            self.content,
            bg="#FFFFFF",
            highlightbackground="#D9DDE2",
            highlightthickness=1
        )

        self.capacity_frame.pack(
            fill="x",
            padx=25,
            pady=20
        )

        self.create_capacity_section()
        self.create_course_list()
        self.page_mousewheel = CanvasMouseWheel(
            self.page_canvas, self.content, self.page_scrollbar)

    def create_header(self):
        title = tk.Label(
            self.content,
            text="Dashboard",
            font=("Arial", 22, "bold"),
            bg="#F1F3F5",
            fg="#07549C"
        )

        title.pack(anchor="w", padx=25, pady=20)

    def _update_page_scroll(self, _event=None):
        self.page_canvas.configure(scrollregion=self.page_canvas.bbox("all"))

    def _resize_page_content(self, event):
        self.page_canvas.itemconfigure(self.content_window, width=event.width)


    def create_stat_card(self, title, value):
        card = tk.Frame(
            self.stats_frame,
            bg="#FFFFFF",
            padx=20,
            pady=15,
            highlightbackground="#D9DDE2",
            highlightthickness=1
        )

        label = tk.Label(
            card,
            text=title,
            font=("Arial", 11),
            fg="#555555",
            bg="#FFFFFF"
        )
        label.pack(anchor="w")

        number = tk.Label(
            card,
            text=value,
            font=("Arial", 24, "bold"),
            fg="#333333",
            bg="#FFFFFF"
        )
        number.pack(anchor="w", pady=(8, 0))

        return card

    def create_capacity_section(self):
        title = tk.Label(
            self.capacity_frame,
            text="Courses Approaching Capacity",
            font=("Arial", 14, "bold"),
            fg="#07549C",
            bg="#FFFFFF"
        )

        title.pack(anchor="w", padx=20, pady=15)
        courses = self.course_service.all()
        capacity = sum(course["capacity"] for course in courses)
        enrolled = sum(self.enrollment_service.count_for_course(course["course_code"])
                       for course in courses)
        tk.Label(self.capacity_frame,
                 text=f"Total capacity: {capacity}   Enrolled: {enrolled}   Available slots: {capacity - enrolled}",
                 font=("Arial", 10, "bold"), fg="#333333", bg="#FFFFFF").pack(
                     anchor="w", padx=20, pady=(0, 10))

    def create_course_list(self):
        self.course_canvas = tk.Canvas(self.capacity_frame, bg="#FFFFFF", height=190,
                                       highlightthickness=0)
        self.course_canvas.pack(side="left", fill="both", expand=True,
                                padx=(10, 0), pady=(0, 10))
        scrollbar = ttk.Scrollbar(self.capacity_frame, orient="vertical",
                                  command=self.course_canvas.yview)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=(0, 10))
        self.course_canvas.configure(yscrollcommand=scrollbar.set)
        self.course_list_frame = tk.Frame(self.course_canvas, bg="#FFFFFF")
        self.course_canvas_window = self.course_canvas.create_window(
            (0, 0), window=self.course_list_frame, anchor="nw")
        self.course_mousewheel = CanvasMouseWheel(
            self.course_canvas, self.course_list_frame, scrollbar)
        self.course_list_frame.bind("<Configure>", self.update_course_scroll)
        self.course_canvas.bind("<Configure>", self.update_course_canvas_width)
        courses = []
        for course in self.course_service.all():
            count = self.enrollment_service.count_for_course(course["course_code"])
            if course["capacity"] and count / course["capacity"] >= 0.8:
                courses.append((course["course_code"], course["title"],
                                f"{count}/{course['capacity']}",
                                f"{course['capacity'] - count} available"))

        if not courses:
            text = ("No courses in the catalog yet." if not self.course_service.all()
                    else "No courses are approaching capacity.")
            tk.Label(self.course_list_frame, text=text, font=("Arial", 10),
                     bg="#FFFFFF", fg="#666666").grid(row=0, column=0,
                                                       sticky="w", padx=10, pady=10)
            self.course_list_frame.grid_columnconfigure(0, weight=1)
            self.course_mousewheel.watch_tree(self.course_list_frame)
            return

        headers = ["Course Code", "Course Name", "Enrollment", "Available Slots"]

        for column, header in enumerate(headers):
            label = tk.Label(
                self.course_list_frame,
                text=header,
                font=("Arial", 10, "bold"),
                bg="#E8EDF2",
                fg="#333333",
                anchor="w",
                padx=10,
                pady=10
            )

            label.grid(row=1, column=column, sticky="ew")

        for row, course in enumerate(courses, start=2):

            for column, value in enumerate(course):
                label = tk.Label(
                    self.course_list_frame,
                    text=value,
                    font=("Arial", 10),
                    bg="#FFFFFF",
                    fg="#333333",
                    anchor="w",
                    padx=10,
                    pady=12
                )

                label.grid(row=row, column=column, sticky="ew")

        self.course_mousewheel.watch_tree(self.course_list_frame)

        for column in range(4):
            self.course_list_frame.grid_columnconfigure(
                column,
                weight=1
            )

    def update_course_scroll(self, _event=None):
        self.course_canvas.configure(scrollregion=self.course_canvas.bbox("all"))

    def update_course_canvas_width(self, event):
        self.course_canvas.itemconfigure(self.course_canvas_window, width=event.width)
