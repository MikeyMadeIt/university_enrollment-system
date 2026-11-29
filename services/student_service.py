"""Student record operations backed by StudentDictionary and linear search."""

from algorithms.searching import linear_search_students
from data_structures.student_dictionary import StudentDictionary
from settings import (ACADEMIC_PROGRAM_DURATIONS_YEARS, CURRENT_ACADEMIC_YEAR,
                      STUDENT_CLASSIFICATIONS, YEAR_LEVELS, cohort_label,
                      year_level_for)
from utils.validators import optional_academic_year


class StudentService:
    def __init__(self, storage, current_academic_year=CURRENT_ACADEMIC_YEAR):
        self.storage = storage
        try:
            self.current_academic_year = int(current_academic_year)
        except (TypeError, ValueError):
            self.current_academic_year = None
        self.students = StudentDictionary()
        for row in storage.load("students.json", []):
            if not isinstance(row, dict):
                continue
            raw_sid = row.get("student_id", row.get("id"))
            sid = str(raw_sid).strip().upper() if raw_sid is not None else ""
            if not sid:
                continue
            first = self._text(row.get("first_name"))
            middle = self._text(row.get("middle_name"))
            last = self._text(row.get("last_name"))
            old_name = self._text(row.get("name"))
            if not first and old_name:
                first, middle, last = self._split_legacy_name(old_name)
            # Preserve the exact legacy display name on load. Explicit edits
            # use the new first/middle/last fields to build the formatted name.
            name = old_name or self._full_name(first, middle, last)
            if not name or not self.students.add_student(sid, name):
                continue
            student = self.students.get_student(sid)
            raw_admission = row.get("admission_year", row.get("cohort_year"))
            admission = self._year(raw_admission)
            student.update({
                "first_name": first,
                "middle_name": middle,
                "last_name": last,
                "email": self._text(row.get("email")),
                "admission_year": admission,
                "academic_program": self._text(row.get("academic_program")),
                "year_level": self._text(row.get("year_level")),
                "classification": self._text(row.get("classification")) or "Regular",
            })
            if not student["year_level"] and student["admission_year"]:
                student["year_level"] = year_level_for(
                    student["admission_year"], self.current_academic_year)
            completed = row.get("completed_courses", [])
            if isinstance(completed, str):
                completed = [code.strip() for code in completed.split(",")]
            if isinstance(completed, (list, tuple, set)):
                for code in completed:
                    if str(code).strip():
                        self.students.add_completed_course(sid, str(code).strip().upper())
            known = {"student_id", "id", "name", "first_name", "middle_name", "last_name",
                     "email", "admission_year", "cohort_year", "academic_program",
                     "year_level", "classification", "completed_courses"}
            student.update({key: value for key, value in row.items() if key not in known})
            if raw_admission not in (None, "") and admission is None:
                student["legacy_admission_year"] = raw_admission

    @staticmethod
    def _text(value):
        return value.strip() if isinstance(value, str) else ""

    def _year(self, value):
        try:
            year = int(value)
            upper = self.current_academic_year if self.current_academic_year is not None else 2200
            return year if 1900 <= year <= upper else None
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _full_name(first, middle, last):
        return " ".join(part for part in (first, middle, last) if part).strip()

    @staticmethod
    def _split_legacy_name(name):
        """Split common legacy 'Last, First Middle' or 'First Middle Last' names."""
        if "," in name:
            last, given = name.split(",", 1)
            parts = given.strip().split()
            return (parts[0] if parts else "", " ".join(parts[1:]), last.strip())
        parts = name.split()
        if not parts:
            return "", "", ""
        return parts[0], " ".join(parts[1:-1]), parts[-1] if len(parts) > 1 else ""

    def add(self, student_id, name=None, email="", completed=None, *,
            first_name=None, middle_name="", last_name=None, admission_year=None,
            cohort_year=None,
            academic_program="", year_level=None, classification="Regular"):
        sid = (student_id or "").strip().upper()
        first = self._text(first_name)
        middle = self._text(middle_name)
        last = self._text(last_name)
        if first_name is not None or last_name is not None:
            full_name = self._full_name(first, middle, last)
            if not first or not last:
                raise ValueError("First name and last name are required")
        else:
            full_name = (name or "").strip()
            pieces = full_name.split()
            first = pieces[0] if pieces else ""
            last = pieces[-1] if len(pieces) > 1 else ""
            middle = " ".join(pieces[1:-1])
        if not sid or not full_name:
            raise ValueError("Student ID and first/last name are required")
        if admission_year not in (None, "") and cohort_year not in (None, ""):
            if str(admission_year) != str(cohort_year):
                raise ValueError("Provide Admission Year only once")
        admission = optional_academic_year(
            admission_year if admission_year not in (None, "") else cohort_year)
        if admission is not None and self.current_academic_year is not None and admission > self.current_academic_year:
            raise ValueError("Admission Year cannot be later than the current academic year")
        if classification not in STUDENT_CLASSIFICATIONS:
            raise ValueError("Select a valid student classification")
        if not self.students.add_student(sid, full_name):
            raise ValueError(f"Student ID {sid} already exists")
        level = self._text(year_level) or (
            year_level_for(admission, self.current_academic_year) if admission else "")
        self.students.get_student(sid).update({
            "first_name": first, "middle_name": middle, "last_name": last,
            "email": self._text(email), "admission_year": admission,
            "academic_program": self._text(academic_program),
            "year_level": level,
            "classification": self._text(classification) or "Regular",
        })
        for code in completed or []:
            if isinstance(code, str) and code.strip():
                self.students.add_completed_course(sid, str(code).strip().upper())
        try:
            self._persist()
        except Exception:
            self.students.delete_student(sid)
            raise
        return self.get(sid)

    def update(self, student_id, **changes):
        sid = (student_id or "").strip().upper()
        if not self.students.student_exist(sid):
            raise ValueError(f"Student {sid} not found")
        current = self.get(sid)
        for key in ("first_name", "middle_name", "last_name", "email", "academic_program",
                    "year_level", "classification"):
            if key in changes:
                current[key] = self._text(changes[key])
        if "cohort_year" in changes and "admission_year" not in changes:
            changes["admission_year"] = changes.pop("cohort_year")
        if "admission_year" in changes:
            current["admission_year"] = optional_academic_year(changes["admission_year"])
            if (current["admission_year"] is not None
                    and self.current_academic_year is not None
                    and current["admission_year"] > self.current_academic_year):
                raise ValueError("Admission Year cannot be later than the current academic year")
        if not current["first_name"] or not current["last_name"]:
            raise ValueError("First name and last name are required")
        if current["classification"] not in STUDENT_CLASSIFICATIONS:
            raise ValueError("Select a valid student classification")
        if current["year_level"] and current["year_level"] not in YEAR_LEVELS:
            raise ValueError("Select a valid current year level")
        if "year_level" not in changes and current["admission_year"]:
            current["year_level"] = year_level_for(current["admission_year"],
                                                    self.current_academic_year)
        previous = {key: value for key, value in self.students.get_student(sid).items()
                    if key != "completed_courses"}
        self.students.update_student(sid, name=self._full_name(
            current["first_name"], current["middle_name"], current["last_name"]),
            **{key: current[key] for key in ("first_name", "middle_name", "last_name",
                                             "email", "admission_year", "academic_program",
                                             "year_level", "classification")})
        try:
            self._persist()
        except Exception:
            self.students.update_student(sid, **previous)
            raise
        return self.get(sid)

    def add_completed_course(self, student_id, course_code):
        sid = (student_id or "").strip().upper()
        code = (course_code or "").strip().upper()
        if not sid or not code:
            raise ValueError("Student ID and course code are required")
        already_completed = self.students.has_completed(sid, code)
        if not self.students.add_completed_course(sid, code):
            raise ValueError(f"Student {sid} not found")
        try:
            self._persist()
        except Exception:
            if not already_completed:
                self.students.get_student(sid)["completed_courses"].discard(code)
            raise

    def remove(self, student_id):
        sid = (student_id or "").strip().upper()
        active = self.storage.load("enrollments.json", [])
        if any(isinstance(row, dict)
               and str(row.get("student_id", row.get("student_id_number", row.get("id", ""))))
               .strip().upper() == sid
               for row in active):
            raise ValueError(f"Student {sid} has active enrollments; drop them before deletion")
        previous = self.students.get_student(sid)
        if not self.students.delete_student(sid):
            raise ValueError(f"Student {sid} not found")
        try:
            self._persist()
        except Exception:
            restored = dict(previous)
            completed = restored.pop("completed_courses", set())
            name = restored.pop("name")
            self.students.add_student(sid, name)
            self.students.update_student(sid, **restored)
            self.students.get_student(sid)["completed_courses"].update(completed)
            raise

    def get(self, student_id):
        sid = (student_id or "").strip().upper()
        row = self.students.get_student(sid)
        if row is None:
            return None
        result = {key: value for key, value in row.items()
                  if key not in {"completed_courses", "name", "first_name", "middle_name",
                                 "last_name", "email", "admission_year", "academic_program",
                                 "year_level", "classification"}}
        admission = row.get("admission_year", row.get("cohort_year"))
        program = row.get("academic_program", "")
        duration = ACADEMIC_PROGRAM_DURATIONS_YEARS.get(program)
        result.update({"student_id": sid, "name": row["name"],
                "first_name": row.get("first_name", ""),
                "middle_name": row.get("middle_name", ""),
                "last_name": row.get("last_name", ""),
                "email": row.get("email", ""),
                "admission_year": admission,
                "cohort_period": cohort_label(admission, duration),
                "academic_program": program,
                "year_level": row.get("year_level", ""),
                "classification": row.get("classification", "Regular"),
                "completed_courses": sorted(row["completed_courses"])})
        return result

    def all(self):
        return [self.get(sid) for sid in self.students.get_all_student()]

    def search_all(self, query):
        return linear_search_students(self.all(), query)

    def search(self, query):
        results = self.search_all(query)
        return results[0] if results else None

    def _persist(self):
        rows = []
        for student in self.all():
            row = dict(student)
            row.pop("cohort_period", None)  # Derived display value, not source data.
            rows.append(row)
        self.storage.save("students.json", rows)

    # Compatibility methods used by the original page wiring and workflow tests.
    def add_student(self, student_id, name, email=""):
        try:
            student = self.add(student_id, name, email)
            return True, student
        except (TypeError, ValueError) as exc:
            return False, str(exc)

    def get_student(self, student_id):
        return self.get(student_id)

    def delete_student(self, student_id):
        try:
            sid = (student_id or "").strip().upper()
            rows = self.storage.load("enrollments.json", [])
            remaining = [row for row in rows if not (
                isinstance(row, dict)
                and str(row.get("student_id", "")).strip().upper() == sid)]
            if len(remaining) != len(rows):
                self.storage.save("enrollments.json", remaining)
            self.remove(student_id)
            return True, "Student deleted"
        except ValueError as exc:
            return False, str(exc)

    def reload(self):
        self.__init__(self.storage, self.current_academic_year)
