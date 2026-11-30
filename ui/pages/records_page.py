
import tkinter as tk
from tkinter import messagebox, ttk
from ui.components.mousewheel import CanvasMouseWheel
from ui.theme import style_treeview


class RecordsPage:

    def __init__(self, parent, enrollment_service, student_service, course_service):
        self.parent = parent
        self.enrollment_service = enrollment_service
        self.student_service = student_service
        self.course_service = course_service

        self.frame = tk.Frame(
            self.parent,
            bg="#F1F3F5"
        )
        self.frame.pack(fill="both", expand=True)

        self.load_enrollment_records()

        self.create_header()
        self.create_enrollment_table()
        self.create_student_search()

    def create_header(self):

        title = tk.Label(
            self.frame,
            text="Enrollment Records",
            font=("Arial", 22, "bold"),
            bg="#F1F3F5",
            fg="#07549C"
        )
        title.pack(
            anchor="w",
            padx=25,
            pady=(25, 5)
        )

        subtitle = tk.Label(
            self.frame,
            text="Review current enrollment records and filter a student's registrations",
            font=("Arial", 10),
            bg="#F1F3F5",
            fg="#555555"
        )
        subtitle.pack(
            anchor="w",
            padx=25
        )

    def create_enrollment_table(self):

        # Enrollment records container
        table_frame = tk.Frame(
            self.frame,
            bg="#FFFFFF"
        )
        table_frame.pack(
            fill="x",
            padx=25,
            pady=15
        )

        section_title = tk.Label(
            table_frame,
            text="Current Active Enrollment Records",
            font=("Arial", 14, "bold"),
            bg="#FFFFFF",
            fg="#07549C"
        )
        section_title.pack(
            anchor="w",
            padx=15,
            pady=(15, 10)
        )

        tree_frame = tk.Frame(
            table_frame,
            bg="#FFFFFF"
        )
        tree_frame.pack(
            fill="x",
            padx=15,
            pady=(0, 15)
        )

        # Enrollment records table
        columns = (
            "student",
            "course",
            "timestamp"
        )

        self.enrollment_table = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=4,
            style="QCU.Treeview"
        )

        self.enrollment_table.heading(
            "student",
            text="Student ID / Name"
        )

        self.enrollment_table.heading(
            "course",
            text="Course Code / Name"
        )

        self.enrollment_table.heading(
            "timestamp",
            text="Date and Time"
        )

        self.enrollment_table.column(
            "student",
            width=170,
            minwidth=125,
            stretch=True,
            anchor="w"
        )

        self.enrollment_table.column(
            "course",
            width=245,
            minwidth=160,
            stretch=True,
            anchor="w"
        )

        self.enrollment_table.column(
            "timestamp",
            width=165,
            minwidth=145,
            stretch=False,
            anchor="center"
        )
        style_treeview(self.enrollment_table, {
            "student": "w", "course": "w", "timestamp": "center"})

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical",
                                  command=self.enrollment_table.yview)
        xscrollbar = ttk.Scrollbar(tree_frame, orient="horizontal",
                                   command=self.enrollment_table.xview)
        self.enrollment_table.configure(yscrollcommand=scrollbar.set,
                                        xscrollcommand=xscrollbar.set)
        self.enrollment_table.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        xscrollbar.grid(row=1, column=0, sticky="ew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        self.empty_records_label = tk.Label(
            tree_frame, text="No active enrollment records yet.",
            font=("Arial", 10), bg="#FFFFFF", fg="#666666")
        if not self.enrollment_records:
            self.empty_records_label.place(relx=0.5, rely=0.5, anchor="center")

        self._populate_records()

    def _populate_records(self):
        self.enrollment_table.delete(*self.enrollment_table.get_children())
        if self.enrollment_records:
            self.empty_records_label.place_forget()
        else:
            self.empty_records_label.place(relx=0.5, rely=0.5, anchor="center")
        for index, record in enumerate(self.enrollment_records):

            student_text = (
                f"{record['student_id']} - "
                f"{record['student_name']}"
            )

            course_text = (
                f"{record['course_code']} - "
                f"{record['course_name']}"
            )

            self.enrollment_table.insert(
                "",
                "end",
                iid=f"{record['student_id']}::{record['course_code']}::{index}",
                values=(
                    student_text,
                    course_text,
                    record.get("timestamp") or ""
                )
            )

    def create_student_search(self):

        # Student search container
        search_frame = tk.Frame(
            self.frame,
            bg="#FFFFFF"
        )
        search_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 25)
        )

        section_title = tk.Label(
            search_frame,
            text="Student Enrollment Search",
            font=("Arial", 14, "bold"),
            bg="#FFFFFF",
            fg="#07549C"
        )
        section_title.pack(
            anchor="w",
            padx=15,
            pady=(15, 10)
        )

        # Search input
        input_frame = tk.Frame(
            search_frame,
            bg="#FFFFFF"
        )
        input_frame.pack(
            fill="x",
            padx=15
        )

        self.student_id_entry = tk.Entry(
            input_frame,
            font=("Arial", 11),
            relief="solid",
            bd=1
        )
        self.student_id_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=8,
            padx=(0, 10)
        )
        self.student_id_entry.insert(0, "Search by ID or name")
        self.student_id_entry.config(fg="#888888")
        self.student_id_entry.bind("<FocusIn>", self.clear_student_search_placeholder)
        self.student_id_entry.bind("<FocusOut>", self.restore_student_search_placeholder)
        self.student_id_entry.bind("<Return>", lambda _event: self.search_student())

        search_button = tk.Button(
            input_frame,
            text="Search Student",
            font=("Arial", 10, "bold"),
            bg="#07549C",
            fg="#FFFFFF",
            activebackground="#06447D",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.search_student
        )
        search_button.pack(side="right")

        # Search result
        self.search_result = tk.Label(
            search_frame,
            text="",
            font=("Arial", 10),
            bg="#FFFFFF",
            fg="#DC3545"
        )
        self.search_result.pack(
            anchor="w",
            padx=15,
            pady=(12, 0)
        )

        # Student name
        self.student_name_label = tk.Label(
            search_frame,
            text="",
            font=("Arial", 11, "bold"),
            bg="#FFFFFF",
            fg="#333333"
        )
        self.student_name_label.pack(
            anchor="w",
            padx=15,
            pady=(5, 5)
        )

        #scrollable enrolled courses container
        course_container = tk.Frame(
            search_frame,
            bg="#FFFFFF"
        )
        course_container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(5, 15)
        )

        self.course_canvas = tk.Canvas(
            course_container,
            bg="#FFFFFF",
            highlightthickness=0,
            height=130
        )
        self.course_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        course_scrollbar = ttk.Scrollbar(
            course_container,
            orient="vertical",
            command=self.course_canvas.yview
        )
        course_scrollbar.pack(
            side="right",
            fill="y"
        )

        self.course_canvas.configure(
            yscrollcommand=course_scrollbar.set
        )

        self.course_result_frame = tk.Frame(
            self.course_canvas,
            bg="#FFFFFF"
        )

        self.course_canvas_window = self.course_canvas.create_window(
            (0, 0),
            window=self.course_result_frame,
            anchor="nw"
        )
        self.course_mousewheel = CanvasMouseWheel(
            self.course_canvas, self.course_result_frame, course_scrollbar)

        self.course_result_frame.bind(
            "<Configure>",
            self.update_course_scroll
        )

        self.course_canvas.bind(
            "<Configure>",
            self.update_course_canvas_width
        )

    def update_course_scroll(self, event=None):

        self.course_canvas.configure(
            scrollregion=self.course_canvas.bbox("all")
        )

    def update_course_canvas_width(self, event):

        self.course_canvas.itemconfigure(
            self.course_canvas_window,
            width=event.width
        )

    def search_student(self):

        query = self.student_id_entry.get().strip()

        self.course_mousewheel.unwatch_tree(self.course_result_frame)
        for widget in self.course_result_frame.winfo_children():
            widget.destroy()

        self.student_name_label.config(text="")

        if not query or query == "Search by ID or name":
            self.search_result.config(
                text="Enter a student ID, first name, or last name.",
                fg="#DC3545"
            )
            return

        matches = self.student_service.search_all(query)
        if not matches:
            self.search_result.config(
                text="No students match this search.",
                fg="#DC3545"
            )
            return

        self.search_result.config(
            text=f"{len(matches)} matching student record(s).",
            fg="#16803C"
        )

        if len(matches) == 1:
            self.student_name_label.config(
                text=f"Student: {matches[0]['student_id']} - {matches[0]['name']}"
            )

        # Each search match is shown with its active enrollment records.
        for student in matches:
            student_id = student["student_id"]
            group = tk.Frame(self.course_result_frame, bg="#FFFFFF")
            group.pack(fill="x", padx=5, pady=(4, 8))
            if len(matches) > 1:
                tk.Label(group, text=f"{student_id} - {student['name']}",
                         font=("Arial", 10, "bold"), bg="#FFFFFF", fg="#07549C",
                         anchor="w").pack(fill="x", padx=5, pady=(2, 3))
            student_records = [
                record for record in self.enrollment_service.for_student(student_id)
                if self.enrollment_service.enrollments.is_duplicate(
                    student_id, record["course_code"])
            ]
            if not student_records:
                tk.Label(group, text="No active enrollment records for this student.",
                         font=("Arial", 9), bg="#FFFFFF", fg="#666666",
                         anchor="w").pack(fill="x", padx=12, pady=2)
                continue
            for record in student_records:
                course = self.course_service.get(record["course_code"])
                course_name = (course["title"] if course else
                               f"Missing course record ({record['course_code']})")
                timestamp = record.get("timestamp") or "Date not recorded"
                course_text = (f"{record['course_code']} - {course_name}  |  "
                               f"Active  |  {timestamp}")
                tk.Label(group, text=course_text, font=("Arial", 9),
                         bg="#F1F3F5", fg="#333333", anchor="w",
                         wraplength=700, justify="left").pack(
                             fill="x", padx=12, pady=2)

        self.course_mousewheel.watch_tree(self.course_result_frame)
        self.course_canvas.yview_moveto(0)

    def clear_student_search_placeholder(self, _event=None):
        if self.student_id_entry.get() == "Search by ID or name":
            self.student_id_entry.delete(0, tk.END)
            self.student_id_entry.config(fg="#333333")

    def restore_student_search_placeholder(self, _event=None):
        if not self.student_id_entry.get().strip():
            self.student_id_entry.insert(0, "Search by ID or name")
            self.student_id_entry.config(fg="#888888")

    def load_enrollment_records(self):
        self.enrollment_records = []
        for enrollment in self.enrollment_service.all():
            student = self.student_service.get(enrollment["student_id"])
            course = self.course_service.get(enrollment["course_code"])
            self.enrollment_records.append({
                **enrollment,
                "student_name": (student["name"] if student else
                                 f"Missing student record ({enrollment['student_id']})"),
                "course_name": (course["title"] if course else
                                f"Missing course record ({enrollment['course_code']})"),
            })
