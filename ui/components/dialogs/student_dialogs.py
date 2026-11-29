import tkinter as tk
from tkinter import ttk, messagebox
from settings import (ACADEMIC_PROGRAMS, CURRENT_ACADEMIC_YEAR_LABEL,
                      STUDENT_CLASSIFICATIONS, YEAR_LEVELS, year_level_for)
from ui.components.dialogs.window_utils import fit_dialog


class StudentRegistrationDialog:

    def __init__(self, parent, on_submit=None, student=None):
        self.parent = parent
        self.on_submit = on_submit
        self.student = student

        self.window = tk.Toplevel(parent)
        self.window.title("Edit Student" if student else "Register Student")
        fit_dialog(self.window, 480, 620, min_width=380, min_height=400)
        self.window.configure(bg="#FFFFFF")

        self.window.transient(parent)
        self.window.grab_set()

        self.create_form()

    def create_form(self):
        title = tk.Label(
            self.window,
            text="Edit Student" if self.student else "Register Student",
            font=("Arial", 18, "bold"),
            bg="#FFFFFF",
            fg="#07549C"
        )
        title.pack(anchor="w", padx=20, pady=(10, 3))

        subtitle = tk.Label(
            self.window,
            text=f"Registrar-managed student record • Academic year {CURRENT_ACADEMIC_YEAR_LABEL}",
            font=("Arial", 10),
            bg="#FFFFFF",
            fg="#555555"
        )
        subtitle.pack(anchor="w", padx=20, pady=(0, 8))

        form = tk.Frame(self.window, bg="#FFFFFF")
        form.pack(fill="both", expand=True, padx=20)
        self.fields = {}
        existing = self.student or {}
        self._entry(form, "Student ID", "student_id", existing.get("student_id", ""),
                    readonly=bool(self.student))
        self._entry(form, "First Name", "first_name", existing.get("first_name", ""))
        self._entry(form, "Middle Name (optional)", "middle_name", existing.get("middle_name", ""))
        self._entry(form, "Last Name", "last_name", existing.get("last_name", ""))
        self._entry(form, "Cohort / Admission Year", "cohort_year",
                    existing.get("cohort_year") or "")
        program_values = ACADEMIC_PROGRAMS
        if existing.get("academic_program") and existing["academic_program"] not in program_values:
            program_values = (*program_values, existing["academic_program"])
        self._combo(form, "Academic Program", "academic_program", program_values,
                    existing.get("academic_program", ""))
        self._combo(form, "Current Year Level", "year_level", YEAR_LEVELS,
                    existing.get("year_level", ""))
        self._combo(form, "Student Classification", "classification",
                    STUDENT_CLASSIFICATIONS, existing.get("classification", "Regular"))
        self._entry(form, "Email (optional)", "email", existing.get("email", ""))

        button_frame = tk.Frame(
            self.window,
            bg="#FFFFFF"
        )
        button_frame.pack(
            fill="x",
            padx=25,
            pady=(5, 20)
        )

        cancel_button = tk.Button(
            button_frame,
            text="Cancel",
            font=("Arial", 10),
            bg="#E5E7EB",
            fg="#333333",
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.window.destroy
        )
        cancel_button.pack(side="right", padx=(10, 0))

        register_button = tk.Button(
            button_frame,
            text="Save Changes" if self.student else "Register Student",
            font=("Arial", 10, "bold"),
            bg="#07549C",
            fg="#FFFFFF",
            activebackground="#06447D",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.register_student
        )
        register_button.pack(side="right")

    def _entry(self, parent, label, key, value="", readonly=False):
        tk.Label(parent, text=label, font=("Arial", 9, "bold"), bg="#FFFFFF",
                 fg="#333333").pack(anchor="w", pady=(3, 0))
        entry = tk.Entry(parent, font=("Arial", 10), relief="solid", bd=1)
        entry.pack(fill="x", pady=(2, 3), ipady=3)
        entry.insert(0, str(value))
        if readonly:
            entry.configure(state="readonly")
        self.fields[key] = entry

    def _combo(self, parent, label, key, values, value=""):
        tk.Label(parent, text=label, font=("Arial", 9, "bold"), bg="#FFFFFF",
                 fg="#333333").pack(anchor="w", pady=(3, 0))
        combo = ttk.Combobox(parent, font=("Arial", 10), state="readonly", values=values)
        combo.pack(fill="x", pady=(2, 3))
        if value:
            combo.set(value)
        self.fields[key] = combo

    def register_student(self):
        try:
            data = {key: widget.get().strip() for key, widget in self.fields.items()}
            admission = data["cohort_year"]
            if admission:
                admission = int(admission)
                if not data["year_level"]:
                    data["year_level"] = year_level_for(admission)
            else:
                admission = None
            data["cohort_year"] = admission
            if not data["first_name"] or not data["last_name"]:
                raise ValueError("First name and last name are required")
            if not data["academic_program"] or not data["year_level"]:
                raise ValueError("Select an academic program and current year level")
            if not data["classification"]:
                raise ValueError("Select a student classification")
            if self.on_submit:
                self.on_submit(data)
            self.window.destroy()
        except (ValueError, OSError) as exc:
            messagebox.showerror("Student", str(exc), parent=self.window)


class ViewStudentDialog:

    def __init__(self, parent, student_id, student_name, completed_courses,
                 on_add_completed=None, courses=(), student=None):
        self.on_add_completed = on_add_completed
        self.available_courses = courses
        self.student_id = student_id
        self.student = student or {}

        self.window = tk.Toplevel(parent)
        self.window.title("Student Information")
        fit_dialog(self.window, 450, 420)
        self.window.configure(bg="#FFFFFF")

        self.window.transient(parent)
        self.window.grab_set()

        self.create_form(
            student_id,
            student_name,
            completed_courses
        )

    def create_form(self, student_id, student_name, completed_courses):

        title = tk.Label(
            self.window,
            text="Student Information",
            font=("Arial", 18, "bold"),
            bg="#FFFFFF",
            fg="#07549C"
        )

        title.pack(
            anchor="w",
            padx=25,
            pady=(25, 20)
        )

        id_label = tk.Label(
            self.window,
            text="Student ID",
            font=("Arial", 10, "bold"),
            bg="#FFFFFF",
            fg="#333333"
        )

        id_label.pack(anchor="w", padx=25)

        id_value = tk.Label(
            self.window,
            text=student_id,
            font=("Arial", 11),
            bg="#FFFFFF",
            fg="#555555"
        )

        id_value.pack(
            anchor="w",
            padx=25,
            pady=(5, 15)
        )

        name_label = tk.Label(
            self.window,
            text="Full Name",
            font=("Arial", 10, "bold"),
            bg="#FFFFFF",
            fg="#333333"
        )

        name_label.pack(anchor="w", padx=25)

        name_value = tk.Label(
            self.window,
            text=student_name,
            font=("Arial", 11),
            bg="#FFFFFF",
            fg="#555555"
        )

        name_value.pack(
            anchor="w",
            padx=25,
            pady=(5, 15)
        )

        details = self.student
        academic_text = "\n".join((
            f"Cohort: {details.get('cohort') or 'Not recorded'}",
            f"Program: {details.get('academic_program') or 'Not recorded'}",
            f"Current year level: {details.get('year_level') or 'Not recorded'}",
            f"Classification: {details.get('classification') or 'Regular'}",
        ))
        tk.Label(self.window, text=academic_text, font=("Arial", 10), bg="#FFFFFF",
                 fg="#555555", justify="left", anchor="w").pack(fill="x", padx=25,
                                                                       pady=(0, 12))

        courses_label = tk.Label(
            self.window,
            text="Completed Courses",
            font=("Arial", 10, "bold"),
            bg="#FFFFFF",
            fg="#333333"
        )

        courses_label.pack(
            anchor="w",
            padx=25
        )

        courses_text = (
            ", ".join(sorted(completed_courses))
            if completed_courses else "None"
        )

        courses_value = tk.Label(
            self.window,
            text=courses_text,
            font=("Arial", 11),
            bg="#FFFFFF",
            fg="#555555",
            wraplength=390,
            justify="left"
        )

        courses_value.pack(
            anchor="w",
            padx=25,
            pady=(5, 15)
        )

        add_course_button = tk.Button(
            self.window,
            text="+ Add Completed Course",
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

        add_course_button.pack(
            anchor="w",
            padx=25,
            pady=(0, 15)
        )

        close_button = tk.Button(
            self.window,
            text="Close",
            font=("Arial", 10),
            bg="#E5E7EB",
            fg="#333333",
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2",
            command=self.window.destroy
        )

        close_button.pack(
            anchor="e",
            padx=25,
            pady=(0, 20)
        )

    def open_add_course_dialog(self):

        AddCompletedCourseDialog(self.window, self.student_id,
                                 self.on_add_completed, self.available_courses)


class AddCompletedCourseDialog:

    def __init__(self, parent, student_id=None, on_submit=None, courses=()):
        self.student_id = student_id
        self.on_submit = on_submit
        self.courses = courses

        self.window = tk.Toplevel(parent)
        self.window.title("Add Completed Course")
        fit_dialog(self.window, 400, 300, min_height=260)
        self.window.configure(bg="#FFFFFF")

        self.window.transient(parent)
        self.window.grab_set()

        self.create_form()

    def create_form(self):

        title = tk.Label(
            self.window,
            text="Add Completed Course",
            font=("Arial", 17, "bold"),
            bg="#FFFFFF",
            fg="#07549C"
        )

        title.pack(
            anchor="w",
            padx=25,
            pady=(25, 5)
        )

        subtitle = tk.Label(
            self.window,
            text="Select a course to add to the student's records.",
            font=("Arial", 9),
            bg="#FFFFFF",
            fg="#555555"
        )

        subtitle.pack(
            anchor="w",
            padx=25,
            pady=(0, 20)
        )

        course_label = tk.Label(
            self.window,
            text="Course",
            font=("Arial", 10, "bold"),
            bg="#FFFFFF",
            fg="#333333"
        )

        course_label.pack(
            anchor="w",
            padx=25
        )

        values = [f"{course['course_code']} - {course['title']}" for course in self.courses]
        self.course_combo = ttk.Combobox(
            self.window,
            font=("Arial", 10),
            state="readonly",
            values=values
        )

        self.course_combo.pack(
            fill="x",
            padx=25,
            pady=(5, 20),
            ipady=5
        )

        button_frame = tk.Frame(
            self.window,
            bg="#FFFFFF"
        )

        button_frame.pack(
            fill="x",
            padx=25,
            pady=(5, 20)
        )

        cancel_button = tk.Button(
            button_frame,
            text="Cancel",
            font=("Arial", 10),
            bg="#E5E7EB",
            fg="#333333",
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.window.destroy
        )

        cancel_button.pack(
            side="right",
            padx=(10, 0)
        )

        add_button = tk.Button(
            button_frame,
            text="Add Course",
            font=("Arial", 10, "bold"),
            bg="#07549C",
            fg="#FFFFFF",
            activebackground="#06447D",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.add_course
        )

        add_button.pack(side="right")

    def add_course(self):

        selected_course = self.course_combo.get()

        if not selected_course:

            messagebox.showwarning(
                "No Course Selected",
                "Please select a course first.",
                parent=self.window
            )

            return

        try:
            code = selected_course.split(" - ", 1)[0]
            if self.on_submit:
                self.on_submit(self.student_id, code)
            self.window.destroy()
        except (ValueError, OSError) as exc:
            messagebox.showerror("Completed Course", str(exc), parent=self.window)
