
import tkinter as tk
from tkinter import messagebox, ttk

from ui.components.dialogs.course_dialogs import (
    AddCourseDialog,
    EnrolledStudentsDialog,
)
from ui.theme import style_treeview


class CoursesPage:

    def __init__(self, parent, course_service, enrollment_service,
                 student_service):
        self.parent = parent
        self.course_service = course_service
        self.enrollment_service = enrollment_service
        self.student_service = student_service

        self.frame = tk.Frame(
            self.parent,
            bg="#F1F3F5"
        )
        self.frame.pack(fill="both", expand=True)

        self.load_courses()
        self.load_students()

        self.create_header()
        self.create_search_bar()
        # Reserve the action area before the expandable table is packed.
        self.create_course_actions()
        self.create_course_table()

    def create_header(self):

        title = tk.Label(
            self.frame,
            text="Courses",
            font=("Arial", 22, "bold"),
            bg="#F1F3F5",
            fg="#07549C"
        )
        title.pack(anchor="w", padx=25, pady=(25, 5))

        subtitle = tk.Label(
            self.frame,
            text="Maintain the university catalog, prerequisites, capacity, slots, and rosters",
            font=("Arial", 10),
            bg="#F1F3F5",
            fg="#555555"
        )
        subtitle.pack(anchor="w", padx=25)

    def create_search_bar(self):

        search_frame = tk.Frame(
            self.frame,
            bg="#F1F3F5"
        )
        search_frame.pack(
            fill="x",
            padx=25,
            pady=(16, 12)
        )

        # Search input
        self.search_entry = tk.Entry(
            search_frame,
            font=("Arial", 11),
            relief="solid",
            bd=1
        )
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=8,
            padx=(0, 10)
        )

        self.search_entry.insert(
            0,
            "Search by course code"
        )
        self.search_entry.config(fg="#888888")
        self.search_entry.bind("<FocusIn>", self.clear_search_placeholder)
        self.search_entry.bind("<FocusOut>", self.restore_search_placeholder)

        # Search button
        search_button = tk.Button(
            search_frame,
            text="Search",
            font=("Arial", 10, "bold"),
            bg="#07549C",
            fg="#FFFFFF",
            activebackground="#06447D",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
            command=self.search_courses
        )
        search_button.pack(side="right")

    def create_course_table(self):

        # Table container
        table_frame = tk.Frame(
            self.frame,
            bg="#FFFFFF"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 10)
        )

        # Table title
        table_title = tk.Label(
            table_frame,
            text="Available Courses",
            font=("Arial", 14, "bold"),
            bg="#FFFFFF",
            fg="#07549C"
        )
        table_title.pack(
            anchor="w",
            padx=15,
            pady=15
        )

        tree_frame = tk.Frame(table_frame, bg="#FFFFFF")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        columns = (
            "course_code",
            "course_name",
            "capacity",
            "enrolled",
            "available",
            "prerequisites"
        )

        self.course_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings"
        )

        self.course_tree.heading(
            "course_code",
            text="Course Code"
        )

        self.course_tree.heading(
            "course_name",
            text="Course Name"
        )

        self.course_tree.heading(
            "capacity",
            text="Capacity"
        )

        self.course_tree.heading(
            "enrolled",
            text="Enrolled"
        )
        self.course_tree.heading("available", text="Available Slots")
        self.course_tree.heading("prerequisites", text="Prerequisites")

        self.course_tree.column(
            "course_code",
            width=110,
            minwidth=95,
            stretch=False,
            anchor="center"
        )

        self.course_tree.column(
            "course_name",
            width=255,
            minwidth=180,
            stretch=True,
            anchor="w"
        )

        self.course_tree.column(
            "capacity",
            width=90,
            minwidth=75,
            stretch=False,
            anchor="center"
        )

        self.course_tree.column(
            "enrolled",
            width=95,
            minwidth=75,
            stretch=False,
            anchor="center"
        )
        self.course_tree.column("available", width=115, minwidth=95, stretch=False,
                                anchor="center")
        self.course_tree.column("prerequisites", width=160, minwidth=110, stretch=True,
                                anchor="w")
        style_treeview(self.course_tree, {
            "course_code": "center", "course_name": "w", "capacity": "center",
            "enrolled": "center", "available": "center", "prerequisites": "w"})

        # Display course records loaded from the course and enrollment services.
        for course_code, details in self.courses.items():

            self.course_tree.insert(
                "",
                "end",
                iid=course_code,
                values=(
                    course_code,
                    details["name"],
                    details["capacity"],
                    len(details["enrolled"]),
                    details["capacity"] - len(details["enrolled"]),
                    ", ".join(sorted(details["prerequisites"])) or "None"
                )
            )

        # Scrollbar
        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=self.course_tree.yview
        )

        xscrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.course_tree.xview)
        self.course_tree.configure(yscrollcommand=scrollbar.set, xscrollcommand=xscrollbar.set)
        self.course_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        xscrollbar.grid(row=1, column=0, sticky="ew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        self.empty_courses_label = tk.Label(
            tree_frame, text="No courses in the catalog yet. Add a course to begin.",
            font=("Arial", 10), bg="#FFFFFF", fg="#666666")
        if not self.courses:
            self.empty_courses_label.place(relx=0.5, rely=0.5, anchor="center")

        # Double-click event
        self.course_tree.bind(
            "<Double-1>",
            self.open_enrolled_students
        )
        self.course_tree.bind(
            "<Delete>",
            lambda _event: self.delete_selected_course()
        )

    def create_course_actions(self):
        actions = tk.Frame(self.frame, bg="#F1F3F5")
        actions.pack(side="bottom", fill="x", padx=25, pady=(0, 12))

        # Add Course button creates an entry in the available course catalog.
        add_button = tk.Button(
            actions,
            text="+ Add Course",
            font=("Arial", 10, "bold"),
            bg="#07549C",
            fg="#FFFFFF",
            activebackground="#06447D",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.open_add_course_dialog
        )

        tk.Button(actions, text="Edit Selected", command=self.edit_selected_course,
                  font=("Arial", 10, "bold"), bg="#E5E7EB", fg="#333333",
                  relief="flat", padx=14, pady=8).pack(side="left")
        tk.Button(actions, text="Delete Selected", command=self.delete_selected_course,
                  font=("Arial", 10, "bold"), bg="#DC3545", fg="#FFFFFF",
                  relief="flat", padx=14, pady=8).pack(side="left", padx=6)
        add_button.pack(side="right")

    def clear_search_placeholder(self, _event=None):
        if self.search_entry.get() == "Search by course code":
            self.search_entry.delete(0, tk.END)
            self.search_entry.config(fg="#333333")

    def restore_search_placeholder(self, _event=None):
        if not self.search_entry.get().strip():
            self.search_entry.insert(0, "Search by course code")
            self.search_entry.config(fg="#888888")

    def open_add_course_dialog(self):
        AddCourseDialog(self.frame, self.courses, self._add_course)

    def _add_course(self, code, title, capacity, prerequisites):
        if self.course_service.get(code):
            self.course_service.update(code, title=title, capacity=capacity,
                                       prerequisites=prerequisites)
        else:
            self.course_service.add(code, title, capacity, prerequisites)
        self.refresh_courses()

    def edit_selected_course(self):
        selected = self.course_tree.selection()
        if not selected:
            messagebox.showwarning("No Course Selected", "Select a course to edit.",
                                   parent=self.frame.winfo_toplevel())
            return
        code = self.course_tree.item(selected[0], "values")[0]
        AddCourseDialog(self.frame, self.courses, self._add_course,
                        self.course_service.get(code))

    def search_courses(self):
        query = self.search_entry.get().strip()
        if query == "Search by course code":
            query = ""
        if not query:
            self.refresh_courses()
            return
        results = self.course_service.search(query)
        self.display_courses(results)

    def delete_selected_course(self):
        selected = self.course_tree.selection()
        if not selected:
            messagebox.showwarning("No Course Selected", "Select a course to delete.",
                                   parent=self.frame.winfo_toplevel())
            return
        code = self.course_tree.item(selected[0], "values")[0]
        if self.course_service.has_dependents(code):
            messagebox.showerror("Course", f"{code} is a prerequisite for another course.",
                                 parent=self.frame.winfo_toplevel())
            return
        if not messagebox.askyesno("Confirm Deletion", f"Delete course {code}? Courses with active enrollments cannot be deleted.",
                                   parent=self.frame.winfo_toplevel()):
            return
        try:
            self.course_service.remove(code)
            self.refresh_courses()
        except (ValueError, OSError) as exc:
            messagebox.showerror("Delete Failed", str(exc), parent=self.frame.winfo_toplevel())

    def display_courses(self, courses):
        for item in self.course_tree.get_children():
            self.course_tree.delete(item)
        if courses:
            self.empty_courses_label.place_forget()
        else:
            self.empty_courses_label.config(
                text=("No courses in the catalog yet. Add a course to begin."
                      if not self.course_service.all() else
                      "No courses match this search."))
            self.empty_courses_label.place(relx=0.5, rely=0.5, anchor="center")
        for row in courses:
            code = row["course_code"]
            enrolled = self.enrollment_service.count_for_course(code)
            self.course_tree.insert("", "end", iid=code, values=(
                code, row["title"], row["capacity"], enrolled,
                row["capacity"] - enrolled,
                ", ".join(row.get("prerequisites", [])) or "None"
            ))

    def refresh_courses(self):
        self.load_courses()
        self.display_courses(self.course_service.all())

    def open_enrolled_students(self, event=None):

        selected_item = self.course_tree.selection()

        if not selected_item:
            return

        course_code = self.course_tree.item(selected_item[0], "values")[0]
        course_details = self.course_service.get(course_code)
        records = self.enrollment_service.for_course(course_code)
        enrolled_ids = [row["student_id"] for row in records]
        EnrolledStudentsDialog(
            self.frame, course_code, course_details["title"], enrolled_ids,
            self.students, course_details.get("prerequisites", []), self.courses,
            self._drop_enrolled_student
        )

    def _drop_enrolled_student(self, student_id, course_code):
        self.enrollment_service.drop(student_id, course_code)
        self.refresh_courses()

    def load_courses(self):
        self.courses = {}
        for course in self.course_service.all():
            code = course["course_code"]
            self.courses[code] = {
                "name": course["title"], "capacity": course["capacity"],
                "enrolled": {row["student_id"] for row in self.enrollment_service.for_course(code)},
                "prerequisites": set(course.get("prerequisites", [])),
            }

    def load_students(self):
        self.students = {row["student_id"]: row for row in self.student_service.all()}


# Testing
# if __name__ == "__main__":
#
#     root = tk.Tk()
#     root.title("QCU Enrollment System")
#     root.geometry("1000x650")
#
#     CoursesPage(root)
#
#     root.mainloop()
