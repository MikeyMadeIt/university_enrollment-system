"""Enrollment rules using the original enrollment structures and graph modules."""

from datetime import datetime

from algorithms.bfs import bfs, bfs_levels
from algorithms.dfs import dfs
from algorithms.prerequisite_graph import build_prerequisite_graph
from algorithms.topological_sort import topological_sort
from data_structures.enrollment_list import EnrollmentList
from data_structures.enrollment_set import EnrollmentSet


class EnrollmentRecord(dict):
    """Mapping record with tuple-style access for legacy page callers."""

    def __getitem__(self, key):
        if key == 0:
            return True
        if key == 1:
            return "Enrollment processed"
        return super().__getitem__(key)


class EnrollmentService:
    def __init__(self, storage, student_service, course_service):
        self.storage = storage
        self.student_service = student_service
        self.course_service = course_service
        self.enrollments = EnrollmentSet()
        self.records = EnrollmentList()
        self.course_service.reset_rosters()
        course_counts = {}
        seen_pairs = set()
        for row in storage.load("enrollments.json", []):
            if not isinstance(row, dict):
                continue
            sid = str(row.get("student_id", row.get("student_id_number", row.get("id", "")))).strip().upper()
            code = str(row.get("course_code", row.get("course_code_id", row.get("course", "")))).strip().upper()
            timestamp = row.get("timestamp", row.get("enrolled_at", row.get("date", "")))
            pair = (sid, code)
            if not sid or not code:
                continue
            normalized = self._normalize_record(row, sid, code, timestamp)
            if pair in seen_pairs:
                # Keep duplicate source rows visible and backed up on the next
                # save, while the set remains the unique active index.
                self.records.records.append(normalized)
                continue
            seen_pairs.add(pair)
            student_exists = self.student_service.get(sid) is not None
            course_exists = self.course_service.get(code) is not None
            # Keep well-formed orphan rows visible to reports and integrity
            # diagnostics, but only valid references enter active indexes.
            if not student_exists or not course_exists:
                self.records.records.append(self._normalize_record(row, sid, code, timestamp))
                continue
            capacity = self.course_service.get(code)["capacity"]
            if course_counts.get(code, 0) >= capacity:
                self.records.records.append(normalized)
                continue
            self.enrollments.add_enrollment(sid, code)
            self.records.records.append(normalized)
            self.course_service.courses.enroll_student(code, sid)
            course_counts[code] = course_counts.get(code, 0) + 1

    def enroll(self, student_id, course_code):
        sid, code = (student_id or "").strip().upper(), (course_code or "").strip().upper()
        student, course = self.student_service.get(sid), self.course_service.get(code)
        if student is None:
            raise ValueError(f"Student {sid} not found")
        if course is None:
            raise ValueError(f"Course {code} not found")
        if self.enrollments.is_duplicate(sid, code):
            raise ValueError("Student is already enrolled in this course")
        completed = {value.upper() for value in student.get("completed_courses", [])}
        if code in completed:
            raise ValueError("Student has already completed this course")

        # The designated graph uses prerequisite -> dependent edges. Walk that
        # graph with the designated DFS to find every prerequisite of this course.
        self.course_service.prerequisite_order()  # raises for a catalog cycle
        graph = self.course_service.prerequisite_graph()
        required = {node for node in graph if node != code and code in dfs(graph, node)}
        missing = required - completed
        if not self.course_service.courses.meets_prerequisites(code, completed) or missing:
            raise ValueError(f"Prerequisites not met. Missing: {', '.join(sorted(missing))}")
        if len(self.enrollments.get_students_of_course(code)) >= course["capacity"]:
            raise ValueError("Course is full")
        if not self.course_service.courses.has_slot(code):
            raise ValueError("Course is full")
        if not self.enrollments.add_enrollment(sid, code):
            raise ValueError("Student is already enrolled in this course")
        if not self.course_service.courses.enroll_student(code, sid):
            self.enrollments.remove_enrollment(sid, code)
            raise ValueError("Course is full")
        record = EnrollmentRecord(self.records.add_record(
            sid, code, datetime.now().astimezone().isoformat(timespec="seconds")))
        self.records.records[-1] = record
        try:
            self._persist()
        except Exception:
            self.enrollments.remove_enrollment(sid, code)
            self.course_service.courses.drop_student(code, sid)
            self.records.records.remove(record)
            raise
        return record

    @staticmethod
    def _normalize_record(row, student_id, course_code, timestamp):
        record = dict(row)
        record.update({"student_id": student_id, "course_code": course_code,
                       "timestamp": timestamp})
        return record

    def drop(self, student_id, course_code):
        sid, code = (student_id or "").strip().upper(), (course_code or "").strip().upper()
        old_records = list(self.records.get_all_records())
        if not self.enrollments.remove_enrollment(sid, code):
            raise ValueError("Enrollment not found")
        self.course_service.courses.drop_student(code, sid)
        self.records.records[:] = [r for r in self.records.get_all_records()
                                   if (r["student_id"], r["course_code"]) != (sid, code)]
        try:
            self._persist()
        except Exception:
            self.enrollments.add_enrollment(sid, code)
            self.course_service.courses.enroll_student(code, sid)
            self.records.records[:] = old_records
            raise
        return True, "Enrollment dropped"

    def drop_all_for_student(self, student_id):
        sid = (student_id or "").strip().upper()
        codes = list(self.enrollments.get_courses_of_student(sid))
        old_records = list(self.records.get_all_records())
        for code in codes:
            self.enrollments.remove_enrollment(sid, code)
            self.course_service.courses.drop_student(code, sid)
        self.records.records[:] = [r for r in self.records.get_all_records()
                                    if r["student_id"] != sid]
        if codes or len(self.records.records) != len(old_records):
            try:
                self._persist()
            except Exception:
                for code in codes:
                    self.enrollments.add_enrollment(sid, code)
                    self.course_service.courses.enroll_student(code, sid)
                self.records.records[:] = old_records
                raise

    def drop_all_for_course(self, course_code):
        code = (course_code or "").strip().upper()
        students = list(self.enrollments.get_students_of_course(code))
        old_records = list(self.records.get_all_records())
        for sid in students:
            self.enrollments.remove_enrollment(sid, code)
            self.course_service.courses.drop_student(code, sid)
        self.records.records[:] = [r for r in self.records.get_all_records() if r["course_code"] != code]
        if students:
            try:
                self._persist()
            except Exception:
                for sid in students:
                    self.enrollments.add_enrollment(sid, code)
                    self.course_service.courses.enroll_student(code, sid)
                self.records.records[:] = old_records
                raise

    def count_for_course(self, course_code):
        return len(self.enrollments.get_students_of_course((course_code or "").strip().upper()))

    def count_active(self):
        return len(self.enrollments.enrollments)

    def count_for_student(self, student_id):
        return len(self.enrollments.get_courses_of_student((student_id or "").strip().upper()))

    def for_student(self, student_id):
        return self.records.filter_by_student((student_id or "").strip().upper())

    def for_course(self, course_code):
        return self.records.filter_by_course((course_code or "").strip().upper())

    def all(self):
        return self.records.get_all_records()

    def get_all_records(self):
        return self.all()

    def reload(self):
        self.__init__(self.storage, self.student_service, self.course_service)

    def orphaned_records(self):
        """Return persisted records whose student or course reference is missing."""
        students = {row["student_id"] for row in self.student_service.all()}
        courses = {row["course_code"] for row in self.course_service.all()}
        result = []
        for row in self.storage.load("enrollments.json", []):
            if not isinstance(row, dict):
                continue
            sid = str(row.get("student_id", row.get("student_id_number", row.get("id", "")))).strip().upper()
            code = str(row.get("course_code", row.get("course_code_id", row.get("course", "")))).strip().upper()
            if sid and code and (sid not in students or code not in courses):
                result.append(row)
        return result

    def cleanup_orphaned_records(self):
        """Remove only orphaned rows, after the caller confirms; save makes a backup."""
        raw = self.storage.load("enrollments.json", [])
        # Compare by normalized identity because JSON loads produce fresh dicts.
        students = {row["student_id"] for row in self.student_service.all()}
        courses = {row["course_code"] for row in self.course_service.all()}
        remaining = []
        removed = 0
        for row in raw:
            if isinstance(row, dict):
                sid = str(row.get("student_id", row.get("student_id_number", row.get("id", "")))).strip().upper()
                code = str(row.get("course_code", row.get("course_code_id", row.get("course", "")))).strip().upper()
                if sid and code and (sid not in students or code not in courses):
                    removed += 1
                    continue
            remaining.append(row)
        if removed:
            self.storage.save("enrollments.json", remaining)
            self.reload()
        return removed

    def prerequisite_dfs(self, course_code):
        return dfs(self.course_service.prerequisite_graph(), course_code.strip().upper())

    def prerequisite_bfs(self, course_code):
        return bfs(self.course_service.prerequisite_graph(), course_code.strip().upper())

    def prerequisite_levels(self, course_code):
        return bfs_levels(self.course_service.prerequisite_graph(), course_code.strip().upper())

    def prerequisite_order(self):
        return topological_sort(self.course_service.prerequisite_graph())

    def _persist(self):
        previous = self.storage.load("enrollments.json", [])
        self.storage.save("enrollments.json", self.all())
        try:
            self.course_service.persist_catalog()
        except Exception:
            # Enrollment rows are the source of truth. Roll their file back if
            # the derived saved roster cache could not be updated.
            self.storage.save("enrollments.json", previous)
            raise
