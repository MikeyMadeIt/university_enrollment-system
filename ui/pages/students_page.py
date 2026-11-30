
import tkinter as tk
from tkinter import ttk, messagebox

from ui.components.dialogs.student_dialogs import (
    StudentRegistrationDialog,
    ViewStudentDialog,
)
from ui.theme import style_treeview


class StudentsPage:

    def __init__(self, parent, student_service, enrollment_service,
                 course_service):
        self.parent = parent
        self.student_service = student_service
        self.enrollment_service = enrollment_service
        self.course_service = course_service

        self.frame = tk.Frame(
            self.parent,
            bg="#F1F3F5"
        )

        self.frame.pack(fill="both", expand=True)

        self.create_header()
        self.create_search_bar()
        self.load_students()
        # Reserve the action area before the expandable table is packed. This
        # keeps the buttons available when the page has limited vertical space.
        self.create_bottom_button()
        self.create_student_table()

    def create_header(self):

        title = tk.Label(
            self.frame,
            text="Students",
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
            text="Registrar-managed student records; search by ID or partial first and last name",
            font=("Arial", 10),
            bg="#F1F3F5",
            fg="#555555"
        )

        subtitle.pack(
            anchor="w",
            padx=25
        )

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
            "Search by ID or name"
        )

        self.search_entry.config(fg="#888888")

        self.search_entry.bind(
            "<FocusIn>",
            self.clear_placeholder
        )

        self.search_entry.bind(
            "<FocusOut>",
            self.restore_placeholder
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_student()
        )

        search_button = tk.Button(
            search_frame,
            text="Search",
            font=("Arial", 10, "bold"),
            bg="#07549C",
            fg="#FFFFFF",
            activebackground="#06447D",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
            command=self.search_student
        )

        search_button.pack(side="right")
        tk.Button(search_frame, text="Show All", command=self.show_all_students,
                  font=("Arial", 10), bg="#E5E7EB", fg="#333333", relief="flat",
                  padx=12, pady=8, cursor="hand2").pack(side="right", padx=(0, 6))

        self.search_result = tk.Label(
            self.frame,
            text="",
            font=("Arial", 9),
            bg="#F1F3F5",
            fg="#DC3545"
        )

        self.search_result.pack(
            anchor="w",
            padx=25,
            pady=(0, 5)
        )

    def clear_placeholder(self, event=None):

        if self.search_entry.get() == "Search by ID or name":
            self.search_entry.delete(0, tk.END)
            self.search_entry.config(fg="#333333")

    def restore_placeholder(self, event=None):

        if not self.search_entry.get().strip():
            self.search_entry.insert(
                0,
                "Search by ID or name"
            )

            self.search_entry.config(fg="#888888")

    def create_student_table(self):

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

        table_title = tk.Label(
            table_frame,
            text="Student Records",
            font=("Arial", 14, "bold"),
            bg="#FFFFFF",
            fg="#07549C"
        )

        table_title.pack(
            anchor="w",
            padx=15,
            pady=12
        )

        tree_frame = tk.Frame(table_frame, bg="#FFFFFF")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        columns = (
            "student_id",
            "name", "program", "year", "classification"
        )

        self.student_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=10
        )

        self.student_tree.heading(
            "student_id",
            text="Student ID"
        )

        self.student_tree.heading(
            "name",
            text="Student Name"
        )
        for col, title in (("program", "Academic Program"), ("year", "Year Level"),
                           ("classification", "Classification")):
            self.student_tree.heading(col, text=title)

        self.student_tree.column(
            "student_id",
            width=125,
            minwidth=105,
            stretch=False,
            anchor="center"
        )

        self.student_tree.column(
            "name",
            width=210,
            minwidth=155,
            stretch=True,
            anchor="w"
        )
        self.student_tree.column("program", width=210, minwidth=150, stretch=True, anchor="w")
        self.student_tree.column("year", width=115, minwidth=100, stretch=False, anchor="center")
        self.student_tree.column("classification", width=120, minwidth=105,
                                 stretch=False, anchor="center")
        style_treeview(self.student_tree, {"student_id": "center", "name": "w",
                                          "program": "w", "year": "center",
                                          "classification": "center"})

        scrollbar = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=self.student_tree.yview
        )

        xscrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.student_tree.xview)
        self.student_tree.configure(yscrollcommand=scrollbar.set, xscrollcommand=xscrollbar.set)
        self.student_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        xscrollbar.grid(row=1, column=0, sticky="ew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        self.empty_students_label = tk.Label(
            tree_frame, text="No student records yet. Register a student to begin.",
            font=("Arial", 10), bg="#FFFFFF", fg="#666666")

        self.student_tree.bind(
            "<Double-1>",
            self.open_view_dialog
        )

        self.display_students(self.students)

    def create_bottom_button(self):

        button_frame = tk.Frame(
            self.frame,
            bg="#F1F3F5"
        )

        button_frame.pack(
            side="bottom",
            fill="x",
            padx=25,
            pady=(0, 20)
        )

        # Add Student button
        edit_button = tk.Button(
            button_frame, text="Edit Student", font=("Arial", 10, "bold"),
            bg="#E5E7EB", fg="#333333", relief="flat", padx=14, pady=8,
            cursor="hand2", command=self.edit_student
        )
        edit_button.pack(side="left")

        add_button = tk.Button(
            button_frame,
            text="+ Add Student",
            font=("Arial", 10, "bold"),
            bg="#07549C",
            fg="#FFFFFF",
            activebackground="#06447D",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
            command=self.open_registration_dialog
        )

        add_button.pack(side="right")

        # Delete Student button
        delete_button = tk.Button(
            button_frame,
            text="Delete Student",
            font=("Arial", 10, "bold"),
            bg="#DC3545",
            fg="#FFFFFF",
            activebackground="#B02A37",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
            command=self.delete_student
        )

        delete_button.pack(
            side="right",
            padx=(0, 10)
        )

    def display_students(self, students):

        for item in self.student_tree.get_children():
            self.student_tree.delete(item)

        entries = students.values() if isinstance(students, dict) else students
        entries = list(entries)
        if entries:
            self.empty_students_label.place_forget()
        else:
            self.empty_students_label.config(
                text=("No student records yet. Register a student to begin."
                      if not self.student_service.all() else
                      "No students match this search."))
            self.empty_students_label.place(relx=0.5, rely=0.5, anchor="center")
        for details in entries:
            student_id = details.get("student_id", "")

            self.student_tree.insert(
                "",
                "end",
                values=(
                    student_id,
                    details.get("name", ""),
                    details.get("academic_program", ""),
                    details.get("year_level", ""),
                    details.get("classification", "")
                )
            )

    def search_student(self):

        query = self.search_entry.get().strip()

        if query == "Search by ID or name" or not query:

            self.search_result.config(
                text="Enter a Student ID, first name, or last name.",
                fg="#DC3545"
            )

            self.display_students(self.students)
            return

        results = self.student_service.search_all(query)

        if not results:

            self.search_result.config(
                text="Student not found.",
                fg="#DC3545"
            )

            self.display_students([])
            return

        self.search_result.config(
            text=f"{len(results)} matching student record(s).",
            fg="#16803C"
        )

        self.display_students(results)

    def show_all_students(self):
        self.search_entry.delete(0, tk.END)
        self.search_entry.insert(0, "Search by ID or name")
        self.search_entry.config(fg="#888888")
        self.search_result.config(text="Showing all student records.", fg="#555555")
        self.display_students(self.students)

    def delete_student(self):

        selected_item = self.student_tree.selection()

        if not selected_item:

            messagebox.showwarning(
                "No Student Selected",
                "Please select a student to delete.",
                parent=self.frame.winfo_toplevel()
            )

            return

        values = self.student_tree.item(
            selected_item[0],
            "values"
        )

        student_id = values[0]
        student_name = values[1]

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete this student?\n\n"
            f"Student ID: {student_id}\n"
            f"Name: {student_name}\n\n"
            f"Active enrollments: {self.enrollment_service.count_for_student(student_id)}",
            parent=self.frame.winfo_toplevel()
        )

        if not confirm:
            return

        try:
            self.enrollment_service.drop_all_for_student(student_id)
            self.student_service.remove(student_id)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Delete Failed", str(exc), parent=self.frame.winfo_toplevel())
            return
        self.load_students()

        #eset search field
        self.search_entry.delete(0, tk.END)
        self.search_entry.insert(
            0,
            "Search by ID or name"
        )
        self.search_entry.config(fg="#888888")

        # refresh table
        self.display_students(self.students)

        self.search_result.config(
            text="Student deleted successfully.",
            fg="#16803C"
        )

    def open_registration_dialog(self):

        StudentRegistrationDialog(self.frame, self._register_student)

    def edit_student(self):
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showwarning("No Student Selected", "Select a student to edit.",
                                   parent=self.frame.winfo_toplevel())
            return
        sid = self.student_tree.item(selected[0], "values")[0]
        StudentRegistrationDialog(self.frame, self._update_student,
                                  self.student_service.get(sid))

    def _register_student(self, data):
        data = dict(data)
        sid = data.pop("student_id")
        self.student_service.add(sid, **data)
        self.load_students()
        self.display_students(self.students)
        self.search_result.config(text="Student registered successfully.", fg="#16803C")

    def _update_student(self, data):
        data = dict(data)
        sid = data.pop("student_id")
        self.student_service.update(sid, **data)
        self.load_students()
        self.display_students(self.students)
        self.search_result.config(text="Student information updated.", fg="#16803C")

    def open_view_dialog(self, event=None):

        selected_item = self.student_tree.selection()

        if not selected_item:
            return

        values = self.student_tree.item(
            selected_item[0],
            "values"
        )

        student_id = values[0]

        student = self.student_service.get(student_id)

        if student is None:
            return

        ViewStudentDialog(
            self.frame.winfo_toplevel(), student_id, student["name"],
            student["completed_courses"], self._add_completed_course,
            self.course_service.all(), student=student
        )

    def _add_completed_course(self, student_id, course_code):
        self.student_service.add_completed_course(student_id, course_code)
        self.load_students()
        self.display_students(self.students)

    #tempo data 4 UI testing
    def load_students(self):
        """Load the real student records from the student service."""
        self.students = {}
        for s in self.student_service.all():
            self.students[s["student_id"]] = {
                "name": s["name"],
                "completed_courses": set(s.get("completed_courses", [])),
                "email": s.get("email", ""),
                "student_id": s["student_id"],
                "academic_program": s.get("academic_program", ""),
                "year_level": s.get("year_level", ""),
                "classification": s.get("classification", "Regular"),
            }
