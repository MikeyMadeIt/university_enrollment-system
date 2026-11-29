import pytest

from services.course_service import CourseService
from services.enrollment_service import EnrollmentService
from services.student_service import StudentService
from storage.json_storage import JsonStorage


# ---------- SAMPLE DATASET ----------
# tmp_path is a throwaway folder from pytest, so the real data/ folder is never touched.
def make_services(tmp_path):
    storage = JsonStorage(str(tmp_path))
    students = StudentService(storage)
    courses = CourseService(storage)
    enrollments = EnrollmentService(storage, students, courses)
    return storage, students, courses, enrollments


def make_sample_services(tmp_path):
    storage, students, courses, enrollments = make_services(tmp_path)
    # prerequisite chain: CS101 -> CS102 -> CS201, plus MA101 on its own
    courses.add("CS101", "Intro to Programming", 2)
    courses.add("CS102", "Data Structures", 1, ["CS101"])
    courses.add("CS201", "Algorithms", 3, ["CS102"])
    courses.add("MA101", "Math", 1)
    students.add("S1", "Alice", completed=["CS101"])
    students.add("S2", "Bob")
    students.add("S3", "Carol")
    return storage, students, courses, enrollments


def reopen(storage):
    return EnrollmentService(storage, StudentService(storage), CourseService(storage))


# ---------- __init__ (loading from enrollments.json) ----------
def test_init_with_no_saved_enrollments_is_empty(tmp_path):
    _, _, _, enrollments = make_services(tmp_path)
    assert enrollments.all() == []


def test_init_loads_saved_enrollments(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [
        {"student_id": "S1", "name": "Student One"},
    ])
    storage.save("courses.json", [{
        "course_code": "CS101", "title": "Intro", "capacity": 2,
        "prerequisites": [],
    }])
    storage.save("enrollments.json", [
        {"student_id": "S1", "course_code": "CS101", "timestamp": "now"},
    ])
    students, courses = StudentService(storage), CourseService(storage)
    enrollments = EnrollmentService(storage, students, courses)
    assert enrollments.all() == [
        {"student_id": "S1", "course_code": "CS101", "timestamp": "now"}
    ]
    assert enrollments.count_for_course("CS101") == 1
    assert courses.get("CS101")["enrolled"] == ["S1"]


def test_init_retains_duplicate_rows_for_integrity_review(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [{"student_id": "S1", "name": "Student One"}])
    storage.save("courses.json", [{"course_code": "CS101", "title": "Intro",
                                   "capacity": 2, "prerequisites": []}])
    storage.save("enrollments.json", [
        {"student_id": "S1", "course_code": "CS101", "timestamp": "a"},
        {"student_id": "S1", "course_code": "CS101", "timestamp": "b"},
    ])
    students, courses = StudentService(storage), CourseService(storage)
    enrollments = EnrollmentService(storage, students, courses)
    assert len(enrollments.all()) == 2
    assert enrollments.count_active() == 1


def test_cleanup_orphaned_records_preserves_valid_rows_and_creates_backup(tmp_path):
    storage = JsonStorage(str(tmp_path))
    students = StudentService(storage)
    courses = CourseService(storage)
    students.add("S1", "Student One")
    courses.add("CS101", "Intro", 3)
    original = [
        {"student_id": "S1", "course_code": "CS101", "timestamp": "valid"},
        {"student_id": "S9", "course_code": "CS101", "timestamp": "missing student"},
        {"student_id": "S1", "course_code": "NOPE", "timestamp": "missing course"},
    ]
    storage.save("enrollments.json", original)
    enrollments = EnrollmentService(storage, students, courses)

    assert len(enrollments.orphaned_records()) == 2
    assert enrollments.cleanup_orphaned_records() == 2
    assert storage.load("enrollments.json", []) == [original[0]]
    assert len(storage.load("enrollments.json.bak", [])) == 3


def test_init_skips_malformed_rows(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("enrollments.json", [
        None,                                             # not a dict
        {"student_id": "", "course_code": "CS101"},       # no student
        {"student_id": "S1", "course_code": ""},          # no course
        {"student_id": "S2", "course_code": "CS101", "timestamp": "ok"},
    ])
    students, courses = StudentService(storage), CourseService(storage)
    enrollments = EnrollmentService(storage, students, courses)
    assert [r["student_id"] for r in enrollments.all()] == ["S2"]


def test_init_normalizes_ids(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("enrollments.json", [
        {"student_id": " s1 ", "course_code": " cs101 ", "timestamp": "now"},
    ])
    students, courses = StudentService(storage), CourseService(storage)
    enrollments = EnrollmentService(storage, students, courses)
    assert enrollments.all()[0]["student_id"] == "S1"
    assert enrollments.all()[0]["course_code"] == "CS101"


# ---------- enroll() ----------
def test_enroll_normal_returns_record(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    record = enrollments.enroll("S1", "CS102")
    assert record["student_id"] == "S1"
    assert record["course_code"] == "CS102"


def test_enroll_record_has_timestamp(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    record = enrollments.enroll("S1", "CS102")
    assert isinstance(record["timestamp"], str)
    assert record["timestamp"] != ""


def test_enroll_updates_count_and_lists(tmp_path):
    _, _, courses, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    assert enrollments.count_for_course("CS102") == 1
    assert len(enrollments.all()) == 1
    assert courses.get("CS102")["enrolled"] == ["S1"]


def test_enroll_saves_to_json(tmp_path):
    storage, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    rows = storage.load("enrollments.json", [])
    assert len(rows) == 1
    assert rows[0]["student_id"] == "S1"
    assert rows[0]["course_code"] == "CS102"


def test_enroll_survives_reopening_the_service(tmp_path):
    storage, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    reopened = reopen(storage)
    assert reopened.count_for_course("CS102") == 1


def test_enroll_normalizes_lowercase_ids(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    record = enrollments.enroll("s1", "cs102")
    assert record["student_id"] == "S1"
    assert record["course_code"] == "CS102"


def test_enroll_course_without_prerequisites(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S2", "CS101")
    assert enrollments.count_for_course("CS101") == 1


def test_enroll_student_not_found_raises(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    with pytest.raises(ValueError, match="Student MISSING not found"):
        enrollments.enroll("MISSING", "CS101")


def test_enroll_course_not_found_raises(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    with pytest.raises(ValueError, match="Course MISSING not found"):
        enrollments.enroll("S1", "MISSING")


def test_enroll_duplicate_raises(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    with pytest.raises(ValueError, match="already enrolled"):
        enrollments.enroll("S1", "CS102")


def test_enroll_already_completed_course_raises(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    with pytest.raises(ValueError, match="already completed"):
        enrollments.enroll("S1", "CS101")  # S1 completed CS101


def test_enroll_missing_prerequisite_raises(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    with pytest.raises(ValueError, match="Prerequisites not met"):
        enrollments.enroll("S2", "CS102")  # S2 has not completed CS101


def test_enroll_missing_prerequisite_names_the_course(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    with pytest.raises(ValueError, match="Missing: CS101"):
        enrollments.enroll("S2", "CS102")


def test_enroll_missing_indirect_prerequisite_raises(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    # S1 completed CS101 only, but CS201 needs CS102 (which needs CS101)
    with pytest.raises(ValueError, match="Prerequisites not met"):
        enrollments.enroll("S1", "CS201")


def test_enroll_all_prerequisites_completed_works(tmp_path):
    _, students, _, enrollments = make_sample_services(tmp_path)
    students.add("S4", "Dan", completed=["CS101", "CS102"])
    record = enrollments.enroll("S4", "CS201")
    assert record["course_code"] == "CS201"


def test_enroll_course_full_raises(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "MA101")  # capacity is 1
    with pytest.raises(ValueError, match="full"):
        enrollments.enroll("S2", "MA101")


def test_enroll_failed_attempt_does_not_change_anything(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "MA101")
    with pytest.raises(ValueError):
        enrollments.enroll("S2", "MA101")
    assert enrollments.count_for_course("MA101") == 1
    assert len(enrollments.all()) == 1
    assert enrollments.enrollments.is_duplicate("S2", "MA101") is False


# ---------- drop() ----------
def test_drop_normal(tmp_path):
    _, _, courses, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    enrollments.drop("S1", "CS102")
    assert enrollments.count_for_course("CS102") == 0
    assert enrollments.all() == []
    assert courses.get("CS102")["enrolled"] == []


def test_drop_frees_slot_for_another_student(tmp_path):
    _, students, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "MA101")  # now full
    enrollments.drop("S1", "MA101")
    enrollments.enroll("S2", "MA101")
    assert enrollments.count_for_course("MA101") == 1


def test_drop_then_enroll_again(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    enrollments.drop("S1", "CS102")
    enrollments.enroll("S1", "CS102")
    assert enrollments.count_for_course("CS102") == 1


def test_drop_saves_to_json(tmp_path):
    storage, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    enrollments.drop("S1", "CS102")
    assert storage.load("enrollments.json", []) == []
    assert reopen(storage).all() == []


def test_drop_accepts_lowercase_ids(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    enrollments.drop("s1", "cs102")
    assert enrollments.all() == []


def test_drop_keeps_other_enrollments(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "MA101")
    enrollments.enroll("S2", "CS101")
    enrollments.drop("S1", "MA101")
    assert [r["student_id"] for r in enrollments.all()] == ["S2"]


def test_drop_not_enrolled_raises(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    with pytest.raises(ValueError, match="Enrollment not found"):
        enrollments.drop("S1", "CS102")


def test_drop_twice_raises(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    enrollments.drop("S1", "CS102")
    with pytest.raises(ValueError, match="Enrollment not found"):
        enrollments.drop("S1", "CS102")


# ---------- drop_all_for_student() ----------
def test_drop_all_for_student_removes_all_their_enrollments(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    enrollments.enroll("S1", "MA101")
    enrollments.drop_all_for_student("S1")
    assert enrollments.for_student("S1") == []
    assert enrollments.count_for_course("CS102") == 0
    assert enrollments.count_for_course("MA101") == 0


def test_drop_all_for_student_keeps_other_students(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "MA101")
    enrollments.enroll("S2", "CS101")
    enrollments.drop_all_for_student("S1")
    assert [r["student_id"] for r in enrollments.all()] == ["S2"]


def test_drop_all_for_student_saves_to_json(tmp_path):
    storage, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "MA101")
    enrollments.drop_all_for_student("S1")
    assert reopen(storage).all() == []


def test_drop_all_for_student_with_no_enrollments_does_nothing(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S2", "CS101")
    enrollments.drop_all_for_student("S3")  # S3 has none
    assert len(enrollments.all()) == 1


def test_drop_all_for_student_unknown_student_does_not_crash(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.drop_all_for_student("MISSING")
    assert enrollments.all() == []


# ---------- drop_all_for_course() ----------
def test_drop_all_for_course_removes_all_students(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S2", "CS101")
    enrollments.enroll("S3", "CS101")
    enrollments.drop_all_for_course("CS101")
    assert enrollments.count_for_course("CS101") == 0
    assert enrollments.for_course("CS101") == []


def test_drop_all_for_course_keeps_other_courses(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S2", "CS101")
    enrollments.enroll("S1", "MA101")
    enrollments.drop_all_for_course("CS101")
    assert [r["course_code"] for r in enrollments.all()] == ["MA101"]


def test_drop_all_for_course_saves_to_json(tmp_path):
    storage, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S2", "CS101")
    enrollments.drop_all_for_course("CS101")
    assert reopen(storage).all() == []


def test_drop_all_for_course_with_nobody_enrolled_does_nothing(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.drop_all_for_course("CS101")
    assert enrollments.all() == []


def test_drop_all_for_course_unknown_course_does_not_crash(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.drop_all_for_course("MISSING")
    assert enrollments.all() == []


# ---------- count_for_course() ----------
def test_count_for_course_zero_when_empty(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.count_for_course("CS101") == 0


def test_count_for_course_counts_students(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S2", "CS101")
    enrollments.enroll("S3", "CS101")
    assert enrollments.count_for_course("CS101") == 2


def test_count_for_course_accepts_lowercase(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S2", "CS101")
    assert enrollments.count_for_course("cs101") == 1


def test_count_for_course_unknown_course_is_zero(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.count_for_course("XXX999") == 0


def test_count_for_course_none_is_zero(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.count_for_course(None) == 0


# ---------- for_student() ----------
def test_for_student_returns_only_their_records(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "MA101")
    enrollments.enroll("S2", "CS101")
    records = enrollments.for_student("S1")
    assert len(records) == 1
    assert records[0]["course_code"] == "MA101"


def test_for_student_multiple_courses(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "CS102")
    enrollments.enroll("S1", "MA101")
    assert len(enrollments.for_student("S1")) == 2


def test_for_student_accepts_lowercase(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "MA101")
    assert len(enrollments.for_student("s1")) == 1


def test_for_student_no_enrollments_returns_empty(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.for_student("S3") == []


def test_for_student_none_returns_empty(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.for_student(None) == []


# ---------- for_course() ----------
def test_for_course_returns_only_that_course(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S2", "CS101")
    enrollments.enroll("S1", "MA101")
    records = enrollments.for_course("CS101")
    assert len(records) == 1
    assert records[0]["student_id"] == "S2"


def test_for_course_multiple_students(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S2", "CS101")
    enrollments.enroll("S3", "CS101")
    assert len(enrollments.for_course("CS101")) == 2


def test_for_course_accepts_lowercase(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S2", "CS101")
    assert len(enrollments.for_course("cs101")) == 1


def test_for_course_nobody_enrolled_returns_empty(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.for_course("CS101") == []


def test_for_course_none_returns_empty(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.for_course(None) == []


# ---------- all() ----------
def test_all_empty(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.all() == []


def test_all_returns_every_record(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    enrollments.enroll("S1", "MA101")
    enrollments.enroll("S2", "CS101")
    enrollments.enroll("S3", "CS101")
    assert len(enrollments.all()) == 3


# ---------- prerequisite_dfs() ----------
def test_prerequisite_dfs_from_first_course(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.prerequisite_dfs("CS101") == ["CS101", "CS102", "CS201"]


def test_prerequisite_dfs_from_last_course(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.prerequisite_dfs("CS201") == ["CS201"]


def test_prerequisite_dfs_accepts_lowercase(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.prerequisite_dfs("cs101") == ["CS101", "CS102", "CS201"]


# ---------- prerequisite_bfs() ----------
def test_prerequisite_bfs_from_first_course(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.prerequisite_bfs("CS101") == ["CS101", "CS102", "CS201"]


def test_prerequisite_bfs_from_last_course(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.prerequisite_bfs("CS201") == ["CS201"]


def test_prerequisite_bfs_accepts_lowercase(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.prerequisite_bfs("cs101") == ["CS101", "CS102", "CS201"]


# ---------- prerequisite_levels() ----------
def test_prerequisite_levels_from_first_course(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.prerequisite_levels("CS101") == {
        "CS101": 0, "CS102": 1, "CS201": 2
    }


def test_prerequisite_levels_accepts_lowercase(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    assert enrollments.prerequisite_levels("cs102") == {"CS102": 0, "CS201": 1}


# ---------- prerequisite_order() ----------
def test_prerequisite_order_puts_prerequisites_first(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    order = enrollments.prerequisite_order()
    assert order.index("CS101") < order.index("CS102") < order.index("CS201")


def test_prerequisite_order_includes_every_course(tmp_path):
    _, _, _, enrollments = make_sample_services(tmp_path)
    order = enrollments.prerequisite_order()
    assert sorted(order) == ["CS101", "CS102", "CS201", "MA101"]
