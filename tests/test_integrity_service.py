from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.integrity_service import IntegrityService
from services.student_service import StudentService
from storage.json_storage import JsonStorage


def test_integrity_check_reports_inconsistent_persisted_records(tmp_path):
    storage = JsonStorage(tmp_path)
    storage.save("students.json", [
        {"student_id": "S1", "name": "Student One"},
        {"student_id": "S2", "name": "Student Two"},
    ])
    storage.save("courses.json", [
        {"course_code": "CS101", "title": "Intro", "capacity": 1,
         "prerequisites": ["MISSING"]},
        {"course_code": "CS102", "title": "Advanced", "capacity": 1,
         "prerequisites": ["CS101"], "enrolled": []},
        {"course_code": "CS103", "title": "Cycle A", "capacity": 2,
         "prerequisites": ["CS104"]},
        {"course_code": "CS104", "title": "Cycle B", "capacity": 2,
         "prerequisites": ["CS103"]},
    ])
    storage.save("enrollments.json", [
        {"student_id": "S1", "course_code": "CS101", "timestamp": "1"},
        {"student_id": "S1", "course_code": "CS102", "timestamp": "valid but prerequisite-violating"},
        {"student_id": "S1", "course_code": "CS101", "timestamp": "2"},
        {"student_id": "S2", "course_code": "CS101", "timestamp": "3"},
        {"student_id": "S9", "course_code": "CS102", "timestamp": "4"},
        {"student_id": "S2", "course_code": "NOPE", "timestamp": "5"},
    ])

    students = StudentService(storage)
    courses = CourseService(storage)
    enrollments = EnrollmentService(storage, students, courses)
    # Simulate an independently corrupted in-memory roster / transaction list.
    courses.courses.get_course("CS102")["enrolled"].add("S2")
    courses.courses.get_course("CS102")["enrolled"].add("NOT-ACTIVE")
    enrollments.enrollments.add_enrollment("S2", "CS102")
    enrollments.records.records.append({
        "student_id": "S2", "course_code": "CS102", "timestamp": "extra",
    })
    issues = IntegrityService(storage, students, courses, enrollments).check()
    codes = {issue["code"] for issue in issues}

    assert {
        "duplicate_enrollment", "missing_student", "missing_course",
        "capacity_violation", "roster_mismatch", "missing_enrollment_record",
        "persisted_roster_mismatch", "invalid_prerequisite", "prerequisite_cycle",
    } <= codes
