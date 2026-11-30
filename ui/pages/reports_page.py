"""Registrar reports, CSV export, and live prerequisite algorithm examples."""

import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from services.integrity_service import IntegrityService
from ui.theme import style_treeview

BLUE, PAGE, WHITE = "#07549C", "#F1F3F5", "#FFFFFF"


class ReportsPage:
    def __init__(self, parent, report_service, course_service=None, enrollment_service=None,
                 student_service=None):
        self.reports = report_service
        self.courses = course_service
        self.enrollments = enrollment_service
        self.students = student_service
        self.integrity = (IntegrityService(student_service.storage, student_service,
                                           course_service, enrollment_service)
                          if student_service and course_service and enrollment_service else None)
        self.frame = tk.Frame(parent, bg=PAGE)
        self.frame.pack(fill="both", expand=True)
        tk.Label(self.frame, text="Reports", font=("Arial", 22, "bold"),
                 bg=PAGE, fg=BLUE).pack(anchor="w", padx=25, pady=(25, 5))
        tk.Label(self.frame, text="Review current student, course, enrollment, and capacity data",
                 font=("Arial", 10), bg=PAGE, fg="#555555").pack(anchor="w", padx=25)
        controls = tk.LabelFrame(self.frame, text="Report Controls", bg=PAGE,
                                 fg=BLUE, padx=8, pady=6)
        controls.pack(fill="x", padx=25, pady=(8, 5))
        filters = tk.Frame(controls, bg=PAGE)
        filters.pack(fill="x", pady=(0, 5))
        self.report_type = tk.StringVar(value="Enrollments")
        ttk.Combobox(filters, textvariable=self.report_type, state="readonly", width=16,
                     values=("Enrollments", "Students", "Course Capacity")).pack(side="left", padx=(0, 7))
        self.sort_key = tk.StringVar(value="student_name")
        ttk.Combobox(filters, textvariable=self.sort_key, state="readonly", width=16,
                     values=("student_name", "course_name", "student_id", "course_code")).pack(side="left")
        actions = tk.Frame(controls, bg=PAGE)
        actions.pack(fill="x")
        self._button(actions, "Refresh", self.refresh).pack(side="left", padx=(0, 6))
        self._button(actions, "Export CSV", self.export_csv).pack(side="left", padx=(0, 6))
        if self.integrity:
            self._button(actions, "Check Data Integrity", self.check_integrity).pack(side="left")
        self.status = tk.Label(controls, text="", bg=PAGE, fg="#16803C", anchor="w",
                               justify="left", wraplength=800)
        self.status.pack(fill="x", pady=(4, 0))
        self.status.bind("<Configure>", lambda event: self.status.configure(
            wraplength=max(200, event.width - 8)))
        if self.integrity:
            repair_actions = tk.Frame(self.frame, bg=PAGE)
            repair_actions.pack(fill="x", padx=25, pady=(0, 6))
            self._button(repair_actions, "Sync Saved Course Rosters",
                         self.sync_course_rosters).pack(side="left", padx=(0, 6))
            self._button(repair_actions, "Clean Orphaned Enrollments",
                         self.cleanup_orphaned_enrollments).pack(side="left")

        # Keep the prerequisite tools in a reserved footer so an expanding
        # report table cannot push the DFS/BFS/order controls out of view.
        graph = tk.LabelFrame(self.frame, text="Prerequisite Tools (live course data)",
                              bg=PAGE, fg=BLUE, padx=8, pady=5)
        graph.pack(side="bottom", fill="x", padx=25, pady=(0, 10))
        self.course_code = tk.StringVar()
        values = [course["course_code"] for course in course_service.all()] if course_service else []
        graph_selection = tk.Frame(graph, bg=PAGE)
        graph_selection.pack(fill="x")
        self.course_combo = ttk.Combobox(
            graph_selection, textvariable=self.course_code, state="readonly", width=16,
            values=values)
        self.course_combo.pack(side="left", padx=(0, 6), pady=(0, 4))
        graph_actions = tk.Frame(graph, bg=PAGE)
        graph_actions.pack(fill="x")
        self._button(graph_actions, "DFS dependents", self.show_dfs).pack(side="left", padx=(0, 6))
        self._button(graph_actions, "BFS levels", self.show_bfs).pack(side="left", padx=(0, 6))
        self._button(graph_actions, "Topological order", self.show_order).pack(side="left")
        self.graph_output = tk.Label(graph, text="Select a course and an operation.",
                                     bg=PAGE, fg="#333333", anchor="w", justify="left",
                                     wraplength=800)
        self.graph_output.pack(fill="x", pady=(5, 0))
        self.graph_output.bind("<Configure>", lambda event: self.graph_output.configure(
            wraplength=max(200, event.width - 16)))

        columns = ("record", "name", "detail", "status", "additional")
        table = tk.Frame(self.frame, bg=WHITE)
        table.pack(fill="both", expand=True, padx=25, pady=(0, 8))
        self.tree = ttk.Treeview(table, columns=columns, show="headings",
                                 style="QCU.Treeview")
        for col, title, width, minwidth, stretch in zip(
                columns, ("Record", "Name", "Detail", "Status", "Additional"),
                (110, 180, 170, 190, 165), (95, 145, 130, 145, 135),
                (False, True, True, True, True)):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, minwidth=minwidth, stretch=stretch,
                             anchor="w")
        yscroll = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        xscroll = ttk.Scrollbar(table, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        table.grid_rowconfigure(0, weight=1)
        table.grid_columnconfigure(0, weight=1)

        self.refresh()

    @staticmethod
    def _button(parent, text, command):
        return tk.Button(parent, text=text, command=command, font=("Arial", 9, "bold"),
                         bg=BLUE, fg=WHITE, activebackground="#06447D", activeforeground=WHITE,
                         relief="flat", padx=10, pady=5, cursor="hand2")

    def refresh(self):
        report_type = self.report_type.get()
        if report_type == "Students":
            self.rows = self.reports.student_report()
            display = [(row["student_id"], row["name"], row.get("academic_program", ""),
                        row.get("year_level", ""), row.get("classification", ""))
                       for row in self.rows]
        elif report_type == "Course Capacity":
            self.rows = self.reports.course_capacity_report()
            display = [(row["course_code"], row["title"], row["capacity"],
                        row["enrolled_count"], row["available_slots"]) for row in self.rows]
        else:
            self.rows = self.reports.enrollment_report(self.sort_key.get())
            display = [(row["student_id"], row["student_name"], row["course_code"],
                        row["course_name"], row.get("timestamp") or "") for row in self.rows]
        if report_type == "Students":
            headers = ("Student ID", "Student Name", "Academic Program", "Year Level",
                       "Classification")
            alignments = ("center", "w", "w", "center", "center")
        elif report_type == "Course Capacity":
            headers = ("Course Code", "Course Name", "Capacity", "Enrolled",
                       "Available Slots")
            alignments = ("center", "w", "center", "center", "center")
        else:
            headers = ("Student ID", "Student Name", "Course Code", "Course Name",
                       "Date and Time")
            alignments = ("center", "w", "center", "w", "center")
        for column, heading in zip(self.tree["columns"], headers):
            self.tree.heading(column, text=heading)
        style_treeview(self.tree, dict(zip(self.tree["columns"], alignments)))
        self.tree.delete(*self.tree.get_children())
        for row in display:
            self.tree.insert("", "end", values=row)
        self.status.config(text=f"{len(self.rows)} {report_type.lower()} records")

    def export_csv(self):
        path = filedialog.asksaveasfilename(parent=self.frame.winfo_toplevel(),
                                            title="Export enrollment report",
                                            defaultextension=".csv",
                                            filetypes=(("CSV files", "*.csv"),))
        if not path:
            return
        if self.rows:
            fields = tuple(self.rows[0].keys())
        elif self.report_type.get() == "Students":
            fields = ("student_id", "name", "academic_program", "year_level", "classification")
        elif self.report_type.get() == "Course Capacity":
            fields = ("course_code", "title", "capacity", "enrolled_count", "available_slots")
        else:
            fields = ("student_id", "course_code", "timestamp", "student_name", "course_name")
        try:
            with open(path, "w", newline="", encoding="utf-8") as output:
                writer = csv.DictWriter(output, fieldnames=fields)
                writer.writeheader()
                writer.writerows({field: (", ".join(str(value) for value in row[field])
                                           if isinstance(row.get(field), (list, set, tuple))
                                           else row.get(field, "")) for field in fields}
                                 for row in self.rows)
            self.status.config(text=f"Exported {len(self.rows)} records")
        except OSError as exc:
            messagebox.showerror("CSV Export", str(exc), parent=self.frame.winfo_toplevel())

    def _selected_code(self):
        return self.course_code.get().strip().upper()

    def show_dfs(self):
        code = self._selected_code()
        self.graph_output.config(text=(str(self.enrollments.prerequisite_dfs(code))
                                       if code else "Select a course first."))

    def show_bfs(self):
        code = self._selected_code()
        if not code:
            self.graph_output.config(text="Select a course first.")
            return
        levels = self.enrollments.prerequisite_levels(code)
        self.graph_output.config(text=f"Traversal: {self.enrollments.prerequisite_bfs(code)}  |  Levels: {levels}")

    def show_order(self):
        try:
            self.graph_output.config(text=f"Valid course order: {self.enrollments.prerequisite_order()}")
        except ValueError as exc:
            self.graph_output.config(text=str(exc), fg="#DC3545")

    def check_integrity(self):
        issues = self.integrity.check()
        if issues:
            summary = "; ".join(issue["message"] for issue in issues[:4])
            self.status.config(text=f"{len(issues)} integrity issue(s): {summary}", fg="#DC3545")
        else:
            self.status.config(text="No data integrity issues found.", fg="#16803C")

    def sync_course_rosters(self):
        confirmed = messagebox.askyesno(
            "Sync Course Rosters",
            "Rebuild saved course roster fields from valid active enrollment records? "
            "A backup of courses.json will be created first.",
            parent=self.frame.winfo_toplevel())
        if not confirmed:
            return
        try:
            self.courses.persist_catalog()
            self.refresh()
            self.status.config(text="Saved course rosters synchronized.", fg="#16803C")
        except (ValueError, OSError) as exc:
            messagebox.showerror("Roster Repair Failed", str(exc),
                                 parent=self.frame.winfo_toplevel())

    def cleanup_orphaned_enrollments(self):
        orphans = self.enrollments.orphaned_records()
        if not orphans:
            self.status.config(text="No orphaned enrollment records found.", fg="#16803C")
            return
        confirmed = messagebox.askyesno(
            "Remove Orphaned Enrollments",
            f"Remove {len(orphans)} enrollment record(s) that refer to missing students or courses? "
            "A backup of enrollments.json will be created first.",
            parent=self.frame.winfo_toplevel())
        if not confirmed:
            return
        try:
            removed = self.enrollments.cleanup_orphaned_records()
            self.refresh()
            self.status.config(text=f"Removed {removed} orphaned enrollment record(s).",
                               fg="#16803C")
        except (ValueError, OSError) as exc:
            messagebox.showerror("Enrollment Cleanup Failed", str(exc),
                                 parent=self.frame.winfo_toplevel())
