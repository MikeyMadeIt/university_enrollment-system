"""Read-only diagnostics for persisted and in-memory enrollment consistency."""

from algorithms.dfs import dfs


class IntegrityService:
    def __init__(self, storage, student_service, course_service, enrollment_service):
        self.storage = storage
        self.students = student_service
        self.courses = course_service
        self.enrollments = enrollment_service

    def check(self):
        issues = []

        def report(code, message, **details):
            issues.append({"code": code, "message": message, **details})

        student_ids = {row["student_id"] for row in self.students.all()}
        course_rows = {row["course_code"]: row for row in self.courses.all()}
        raw_students = self.storage.load("students.json", [])
        seen_students = set()
        for row in raw_students:
            if (not isinstance(row, dict) or not (row.get("student_id") or row.get("id"))
                    or not (row.get("name") or (row.get("first_name") and row.get("last_name")))):
                report("invalid_student", "Student row is malformed")
                continue
            sid = str(row.get("student_id", row.get("id"))).strip().upper()
            if sid in seen_students:
                report("duplicate_student", f"Duplicate student ID {sid}", student_id=sid)
            seen_students.add(sid)
        raw_courses = self.storage.load("courses.json", [])
        seen_courses = set()
        persisted_rosters = {}
        for row in raw_courses:
            if not isinstance(row, dict) or not (row.get("course_code") or row.get("code")):
                report("invalid_course", "Course row is malformed")
                continue
            code = str(row.get("course_code", row.get("code"))).strip().upper()
            if code in seen_courses:
                report("duplicate_course", f"Duplicate course code {code}", course_code=code)
            seen_courses.add(code)
            try:
                capacity = int(row.get("capacity", 0))
            except (TypeError, ValueError):
                capacity = 0
            if capacity <= 0 or not (row.get("title") or row.get("name")):
                report("invalid_course", f"Course {code} has an invalid title or capacity",
                       course_code=code)
            if "enrolled" in row:
                roster = row["enrolled"]
                if isinstance(roster, (list, tuple, set)):
                    persisted_rosters[code] = {str(sid).strip().upper() for sid in roster
                                               if str(sid).strip()}
                else:
                    report("invalid_course_roster", f"Course {code} has an invalid enrolled roster",
                           course_code=code)
        raw = self.storage.load("enrollments.json", [])
        graph = self.courses.prerequisite_graph()
        seen = set()
        counts = {}
        persisted_pairs = set()
        for row in raw:
            if not isinstance(row, dict):
                report("invalid_enrollment", "Enrollment row is not an object")
                continue
            sid = str(row.get("student_id", row.get("student_id_number", row.get("id", "")))).strip().upper()
            code = str(row.get("course_code", row.get("course_code_id", row.get("course", "")))).strip().upper()
            pair = (sid, code)
            if pair in seen:
                report("duplicate_enrollment", f"Duplicate enrollment for {sid} in {code}",
                       student_id=sid, course_code=code)
            seen.add(pair)
            persisted_pairs.add(pair)
            if sid not in student_ids:
                report("missing_student", f"Enrollment references missing student {sid}",
                       student_id=sid, course_code=code)
            if code not in course_rows:
                report("missing_course", f"Enrollment references missing course {code}",
                       student_id=sid, course_code=code)
            elif sid in student_ids:
                student = self.students.get(sid)
                completed = {value.upper() for value in student.get("completed_courses", [])}
                required = {node for node in graph if node != code and code in dfs(graph, node)}
                missing = required - completed
                if missing:
                    report("prerequisite_violation", f"{sid} is active in {code} without "
                           f"completed prerequisites: {', '.join(sorted(missing))}",
                           student_id=sid, course_code=code, missing=sorted(missing))
            counts[code] = counts.get(code, 0) + 1

        for code, count in counts.items():
            course = course_rows.get(code)
            if course and count > course["capacity"]:
                report("capacity_violation", f"{code} has {count} enrollments for capacity "
                       f"{course['capacity']}", course_code=code, count=count,
                       capacity=course["capacity"])

        active_pairs = set(self.enrollments.enrollments.enrollments)
        for pair in sorted(persisted_pairs - active_pairs):
            report("orphaned_enrollment", f"Persisted enrollment {pair[0]}/{pair[1]} "
                   "was excluded from active records", student_id=pair[0], course_code=pair[1])
        for pair in sorted(active_pairs - persisted_pairs):
            report("missing_enrollment_record", f"Active enrollment {pair[0]}/{pair[1]} "
                   "is not persisted", student_id=pair[0], course_code=pair[1])

        for code, course in self.courses.courses.get_all_courses().items():
            roster = set(course["enrolled"])
            expected = {sid for sid, ccode in active_pairs if ccode == code}
            if roster != expected:
                report("roster_mismatch", f"Course roster for {code} differs from active records",
                       course_code=code, roster=sorted(roster), expected=sorted(expected))
            for prereq in course["prerequisites"]:
                if prereq not in course_rows:
                    report("invalid_prerequisite", f"{code} references missing prerequisite {prereq}",
                           course_code=code, prerequisite=prereq)
        for code, roster in persisted_rosters.items():
            expected = {sid for sid, ccode in persisted_pairs
                        if ccode == code and sid in student_ids}
            if roster != expected:
                report("persisted_roster_mismatch",
                       f"Saved course roster for {code} differs from enrollment records",
                       course_code=code, roster=sorted(roster), expected=sorted(expected))
        try:
            self.courses.prerequisite_order()
        except ValueError as exc:
            report("prerequisite_cycle", str(exc))

        for issue in self.storage.read_issues:
            report("storage_read_issue", f"{issue['file']}: {issue['error']}",
                   file=issue["file"])
        return issues
