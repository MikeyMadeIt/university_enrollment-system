import json
import pytest

from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.report_service import ReportService
from services.student_service import StudentService
from storage.json_storage import JsonStorage


def test_save_refuses_to_drop_malformed_existing_collection_row(tmp_path):
    storage = JsonStorage(tmp_path)
    malformed = [{"student_id": "S1", "name": "Valid"}, {"unexpected": "keep me"}]
    original_text = json.dumps(malformed)
    (tmp_path / "students.json").write_text(original_text, encoding="utf-8")

    with pytest.raises(ValueError, match="unrecognized records"):
        storage.save("students.json", [{"student_id": "S2", "name": "Next"}])

    assert (tmp_path / "students.json").read_text(encoding="utf-8") == original_text


def test_keyed_legacy_student_records_load_and_migrate_with_backup(tmp_path):
    storage = JsonStorage(tmp_path)
    original = {
        "25-0543": {"name": "Ricamata, Michael", "completed_courses": ["CS101"],
                    "legacy_note": "keep this"},
    }
    (tmp_path / "students.json").write_text(json.dumps(original), encoding="utf-8")
    service = StudentService(storage)

    student = service.get("25-0543")
    assert student["name"] == "Ricamata, Michael"
    assert student["first_name"] == "Michael"
    assert student["last_name"] == "Ricamata"
    assert student["completed_courses"] == ["CS101"]
    assert student["legacy_note"] == "keep this"

    service.add("25-0700", first_name="New", last_name="Student", admission_year=2026)
    migrated = json.loads((tmp_path / "students.json").read_text(encoding="utf-8"))
    backup = json.loads((tmp_path / "students.json.bak").read_text(encoding="utf-8"))
    assert backup == original
    assert len(migrated) == 2
    assert next(row for row in migrated if row["student_id"] == "25-0543")["legacy_note"] == "keep this"


def test_keyed_legacy_courses_keep_rosters_and_enrollments_during_migration(tmp_path):
    storage = JsonStorage(tmp_path)
    student_data = {"S1": {"name": "Student One", "completed_courses": []}}
    course_data = {
        "CS101": {"name": "Intro", "capacity": 3, "enrolled": ["S1"],
                  "prerequisites": [], "legacy_note": "keep this"},
    }
    (tmp_path / "students.json").write_text(json.dumps(student_data), encoding="utf-8")
    (tmp_path / "courses.json").write_text(json.dumps(course_data), encoding="utf-8")
    storage.save("enrollments.json", [
        {"student_id": "S1", "student_name": "Student One", "course_code": "CS101",
         "course_name": "Intro", "timestamp": "now"},
    ])

    students, courses = StudentService(storage), CourseService(storage)
    enrollments = EnrollmentService(storage, students, courses)
    reports = ReportService(students, courses, enrollments)
    assert reports.enrollment_report()[0]["student_name"] == "Student One"
    assert courses.get("CS101")["enrolled"] == ["S1"]

    courses.add("CS102", "Next Course", 3, ["CS101"])
    migrated = json.loads((tmp_path / "courses.json").read_text(encoding="utf-8"))
    backup = json.loads((tmp_path / "courses.json.bak").read_text(encoding="utf-8"))
    original_row = next(row for row in migrated if row["course_code"] == "CS101")
    assert backup == course_data
    assert original_row["enrolled"] == ["S1"]
    assert original_row["legacy_note"] == "keep this"
    assert len(enrollments.all()) == 1
