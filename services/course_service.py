"""Course operations backed by CourseDictionary and prerequisite algorithms."""

from algorithms.prerequisite_graph import build_prerequisite_graph
from algorithms.searching import search_courses_by_keyword
from algorithms.topological_sort import topological_sort
from data_structures.course_dictionary import CourseDictionary
from utils.validators import positive_integer


class CourseService:
    def __init__(self, storage):
        self.storage = storage
        self.courses = CourseDictionary()
        for row in storage.load("courses.json", []):
            if not isinstance(row, dict):
                continue
            code = row.get("course_code", row.get("code"))
            title = row.get("title", row.get("name", ""))
            if not code or not isinstance(title, str) or not title.strip():
                continue
            try:
                capacity = int(row.get("capacity", 0))
            except (TypeError, ValueError):
                continue
            if capacity <= 0:
                continue
            prerequisites = row.get("prerequisites", [])
            if not isinstance(prerequisites, (list, tuple, set)):
                prerequisites = []
            prerequisites = [str(value).strip().upper() for value in prerequisites
                             if str(value).strip()]
            self.courses.add_course(str(code).strip().upper(), title.strip(), capacity,
                                    prerequisites)

    def add(self, code, title, capacity, prerequisites=None):
        code, title = (code or "").strip().upper(), (title or "").strip()
        if not code or not title:
            raise ValueError("Course code and title are required")
        capacity = positive_integer(capacity)
        prereqs = list(dict.fromkeys(str(p).strip().upper() for p in (prerequisites or []) if str(p).strip()))
        if code in prereqs:
            raise ValueError("A course cannot be its own prerequisite")
        for prereq in prereqs:
            if not self.courses.course_exists(prereq):
                raise ValueError(f"Prerequisite course {prereq} does not exist")
        if not self.courses.add_course(code, title, capacity, prereqs):
            raise ValueError(f"Course {code} already exists or capacity is invalid")
        try:
            self._persist()
        except Exception:
            del self.courses.courses[code]
            raise
        return self.get(code)

    def update(self, code, *, title=None, capacity=None, prerequisites=None):
        code = (code or "").strip().upper()
        current = self.courses.get_course(code)
        if current is None:
            raise ValueError(f"Course {code} not found")
        title = current["name"] if title is None else (title or "").strip()
        if not title:
            raise ValueError("Course name is required")
        capacity = current["capacity"] if capacity is None else capacity
        capacity = positive_integer(capacity)
        active_count = max(len(current["enrolled"]), self._active_enrollment_count(code))
        if capacity < active_count:
            raise ValueError("Capacity cannot be lower than the current enrollment")
        prereqs = (set(current["prerequisites"]) if prerequisites is None else
                   {str(value).strip().upper() for value in prerequisites if str(value).strip()})
        if code in prereqs:
            raise ValueError("A course cannot be its own prerequisite")
        for prerequisite in prereqs:
            if not self.courses.course_exists(prerequisite):
                raise ValueError(f"Prerequisite course {prerequisite} does not exist")
        old_values = (current["name"], current["capacity"], set(current["prerequisites"]))
        current["name"], current["capacity"], current["prerequisites"] = title, capacity, prereqs
        try:
            self.prerequisite_order()
            self._persist()
        except Exception:
            current["name"], current["capacity"], current["prerequisites"] = old_values
            raise
        return self.get(code)

    def remove(self, code):
        code = (code or "").strip().upper()
        if not self.courses.course_exists(code):
            raise ValueError(f"Course {code} not found")
        for dependent, course in self.courses.get_all_courses().items():
            if dependent != code and code in course["prerequisites"]:
                raise ValueError(f"Course {code} is a prerequisite for {dependent}")
        if self.courses.get_course(code)["enrolled"] or self._active_enrollment_count(code):
            raise ValueError(f"Course {code} still has enrolled students")
        # The original CourseDictionary has no delete method; removal from its
        # authoritative mapping is the only available operation.
        removed = self.courses.courses.pop(code)
        try:
            self._persist()
        except Exception:
            self.courses.courses[code] = removed
            raise

    def _active_enrollment_count(self, code):
        rows = self.storage.load("enrollments.json", [])
        return len({str(row.get("student_id", "")).strip().upper()
                    for row in rows if isinstance(row, dict)
                    and str(row.get("course_code", "")).strip().upper() == code})

    def has_dependents(self, code):
        code = (code or "").strip().upper()
        return any(dependent != code and code in course["prerequisites"]
                   for dependent, course in self.courses.get_all_courses().items())

    def get(self, code):
        code = (code or "").strip().upper()
        row = self.courses.get_course(code)
        if row is None:
            return None
        enrolled_count = len(row["enrolled"])
        return {"course_code": code, "title": row["name"], "name": row["name"],
                "capacity": row["capacity"], "prerequisites": list(row["prerequisites"]),
                "enrolled": list(row["enrolled"]), "enrolled_count": enrolled_count,
                "available_slots": row["capacity"] - enrolled_count,
                "enrollment_percent": (100 * enrolled_count / row["capacity"]
                                       if row["capacity"] else 0)}

    def all(self):
        return [self.get(code) for code in self.courses.get_all_courses()]

    def search(self, keyword):
        keyword = (keyword or "").strip()
        if not keyword:
            return []
        return [{**course, "course_code": code} for code, course in
                search_courses_by_keyword(self.courses.get_all_courses(), keyword)]

    def prerequisite_graph(self):
        return build_prerequisite_graph(self.courses.get_all_courses())

    def prerequisite_order(self):
        return topological_sort(self.prerequisite_graph())

    def _persist(self):
        self.storage.save("courses.json", [
            {"course_code": c["course_code"], "title": c["title"],
             "capacity": c["capacity"], "prerequisites": c["prerequisites"]}
            for c in self.all()
        ])

    # Compatibility methods used by the original page wiring and workflow tests.
    def add_course(self, code, title, capacity, prerequisites=None):
        try:
            course = self.add(code, title, capacity, prerequisites)
            return True, course
        except (TypeError, ValueError) as exc:
            return False, str(exc)

    def delete_course(self, code):
        try:
            self.remove(code)
            return True, "Course deleted"
        except ValueError as exc:
            return False, str(exc)

    def get_roster(self, code):
        course = self.get(code)
        return list(course["enrolled"]) if course else []

    def reload(self):
        self.__init__(self.storage)
