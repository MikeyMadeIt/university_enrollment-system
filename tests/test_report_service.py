from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.report_service import ReportService
from services.student_service import StudentService
from storage.json_storage import JsonStorage


# ---------- SAMPLE DATASET ----------
# tmp_path is a throwaway folder from pytest, so the real data/ folder is never touched.
def make_services(tmp_path):
    storage = JsonStorage(str(tmp_path))
    students = StudentService(storage)
    courses = CourseService(storage)
    enrollments = EnrollmentService(storage, students, courses)
    reports = ReportService(students, courses, enrollments)
    return storage, students, courses, enrollments, reports


def make_sample_services(tmp_path):
    storage, students, courses, enrollments, reports = make_services(tmp_path)
    courses.add("CS101", "Programming", 5)
    courses.add("MA101", "Math", 5)
    courses.add("PE101", "Physical Education", 5)
    students.add("S1", "Alice")
    students.add("S2", "Bob")
    students.add("S3", "Carol")
    # Enrolled on purpose in an order that is NOT sorted,
    # so the sorting tests really prove something.
    enrollments.enroll("S3", "MA101")  # Carol, Math
    enrollments.enroll("S1", "CS101")  # Alice, Programming
    enrollments.enroll("S2", "PE101")  # Bob, Physical Education
    return storage, students, courses, enrollments, reports


def student_ids(rows):
    return [row["student_id"] for row in rows]


# ---------- enrollment_report(): basic ----------
def test_report_empty_when_no_enrollments(tmp_path):
    _, _, _, _, reports = make_services(tmp_path)
    assert reports.enrollment_report() == []


def test_report_has_one_row_per_enrollment(tmp_path):
    _, _, _, _, reports = make_sample_services(tmp_path)
    assert len(reports.enrollment_report()) == 3


def test_report_row_has_all_fields(tmp_path):
    _, _, _, _, reports = make_sample_services(tmp_path)
    row = reports.enrollment_report()[0]
    for key in ("student_id", "course_code", "timestamp",
                "student_name", "course_name"):
        assert key in row


def test_report_fills_in_student_and_course_names(tmp_path):
    _, _, _, _, reports = make_sample_services(tmp_path)
    rows = {row["student_id"]: row for row in reports.enrollment_report()}
    assert rows["S1"]["student_name"] == "Alice"
    assert rows["S1"]["course_name"] == "Programming"
    assert rows["S2"]["student_name"] == "Bob"
    assert rows["S2"]["course_name"] == "Physical Education"
    assert rows["S3"]["student_name"] == "Carol"
    assert rows["S3"]["course_name"] == "Math"


def test_report_keeps_the_enrollment_timestamp(tmp_path):
    _, students, courses, enrollments, reports = make_services(tmp_path)
    courses.add("CS101", "Programming", 5)
    students.add("S1", "Alice")
    record = enrollments.enroll("S1", "CS101")
    row = reports.enrollment_report()[0]
    assert row["timestamp"] == record["timestamp"]


def test_report_student_in_two_courses_gives_two_rows(tmp_path):
    _, students, courses, enrollments, reports = make_services(tmp_path)
    courses.add("CS101", "Programming", 5)
    courses.add("MA101", "Math", 5)
    students.add("S1", "Alice")
    enrollments.enroll("S1", "CS101")
    enrollments.enroll("S1", "MA101")
    rows = reports.enrollment_report()
    assert len(rows) == 2
    assert all(row["student_name"] == "Alice" for row in rows)


# ---------- enrollment_report(): sorting ----------
def test_report_default_sort_is_by_student_name(tmp_path):
    _, _, _, _, reports = make_sample_services(tmp_path)
    rows = reports.enrollment_report()
    assert [row["student_name"] for row in rows] == ["Alice", "Bob", "Carol"]


def test_report_sort_by_student_name(tmp_path):
    _, _, _, _, reports = make_sample_services(tmp_path)
    rows = reports.enrollment_report("student_name")
    assert student_ids(rows) == ["S1", "S2", "S3"]


def test_report_sort_by_course_name(tmp_path):
    _, _, _, _, reports = make_sample_services(tmp_path)
    rows = reports.enrollment_report("course_name")
    # Math, Physical Education, Programming
    assert [row["course_name"] for row in rows] == [
        "Math", "Physical Education", "Programming"
    ]
    assert student_ids(rows) == ["S3", "S2", "S1"]


def test_report_sort_by_student_id(tmp_path):
    _, _, _, _, reports = make_sample_services(tmp_path)
    rows = reports.enrollment_report("student_id")
    assert student_ids(rows) == ["S1", "S2", "S3"]


def test_report_sort_by_course_code(tmp_path):
    _, _, _, _, reports = make_sample_services(tmp_path)
    rows = reports.enrollment_report("course_code")
    # CS101, MA101, PE101
    assert [row["course_code"] for row in rows] == ["CS101", "MA101", "PE101"]
    assert student_ids(rows) == ["S1", "S3", "S2"]


def test_report_invalid_sort_falls_back_to_student_name(tmp_path):
    _, _, _, _, reports = make_sample_services(tmp_path)
    rows = reports.enrollment_report("nonsense")
    assert [row["student_name"] for row in rows] == ["Alice", "Bob", "Carol"]


def test_report_none_sort_falls_back_to_student_name(tmp_path):
    _, _, _, _, reports = make_sample_services(tmp_path)
    rows = reports.enrollment_report(None)
    assert [row["student_name"] for row in rows] == ["Alice", "Bob", "Carol"]


def test_report_sorting_does_not_change_the_original_enrollments(tmp_path):
    _, _, _, enrollments, reports = make_sample_services(tmp_path)
    reports.enrollment_report("student_name")
    # original order is still the order they enrolled: Carol, Alice, Bob
    assert student_ids(enrollments.all()) == ["S3", "S1", "S2"]
    assert len(enrollments.all()) == 3


# ---------- enrollment_report(): missing data ----------
def test_report_unknown_student_and_course(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("enrollments.json", [
        {"student_id": "S9", "course_code": "NOPE", "timestamp": "now"},
    ])
    students = StudentService(storage)
    courses = CourseService(storage)
    enrollments = EnrollmentService(storage, students, courses)
    reports = ReportService(students, courses, enrollments)

    row = reports.enrollment_report()[0]
    assert row["student_name"] == "Missing student record (S9)"
    assert row["course_name"] == "Missing course record (NOPE)"
    assert row["student_id"] == "S9"
    assert row["course_code"] == "NOPE"


# ---------- enrollment_report(): stays up to date ----------
def test_report_updates_after_new_enrollment(tmp_path):
    _, students, _, enrollments, reports = make_sample_services(tmp_path)
    students.add("S4", "Dan")
    enrollments.enroll("S4", "CS101")
    rows = reports.enrollment_report()
    assert len(rows) == 4
    assert "Dan" in [row["student_name"] for row in rows]


def test_report_updates_after_drop(tmp_path):
    _, _, _, enrollments, reports = make_sample_services(tmp_path)
    enrollments.drop("S3", "MA101")
    rows = reports.enrollment_report()
    assert len(rows) == 2
    assert "S3" not in student_ids(rows)
