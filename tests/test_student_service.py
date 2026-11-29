import pytest

from services.student_service import StudentService
from storage.json_storage import JsonStorage


# ---------- SAMPLE DATASET ----------
# tmp_path is a throwaway folder from pytest, so the real data/ folder is never touched.
def make_service(tmp_path):
    storage = JsonStorage(str(tmp_path))
    return storage, StudentService(storage)


def make_sample_service(tmp_path):
    storage, service = make_service(tmp_path)
    service.add("S1", "Alice", "alice@example.com", ["CS101"])
    service.add("S2", "Bob")
    service.add("S3", "Carol")
    return storage, service


def as_list(result):
    """The name search may return one record or a list of records; handle both."""
    if result is None:
        return []
    if isinstance(result, dict):
        return [result]
    return list(result)


# ---------- __init__ (loading from students.json) ----------
def test_init_with_no_saved_students_is_empty(tmp_path):
    _, service = make_service(tmp_path)
    assert service.all() == []


def test_init_loads_saved_students(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [{
        "student_id": "S1", "name": "Alice", "email": "alice@example.com",
        "completed_courses": ["CS101"],
    }])
    service = StudentService(storage)
    student = service.get("S1")
    assert student["name"] == "Alice"
    assert student["email"] == "alice@example.com"
    assert student["completed_courses"] == ["CS101"]


def test_init_accepts_id_key(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [{"id": "S1", "name": "Alice"}])
    service = StudentService(storage)
    assert service.get("S1")["name"] == "Alice"


def test_init_accepts_numeric_id(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [{"student_id": 2024, "name": "Alice"}])
    service = StudentService(storage)
    assert service.get("2024")["name"] == "Alice"


def test_init_cleans_id_name_and_completed_courses(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [{
        "student_id": " s1 ", "name": "  Alice  ",
        "completed_courses": [" cs101 ", "ma101"],
    }])
    service = StudentService(storage)
    student = service.get("S1")
    assert student["name"] == "Alice"
    assert sorted(student["completed_courses"]) == ["CS101", "MA101"]


def test_init_skips_malformed_rows(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [
        None,                                        # not a dict
        {"student_id": "", "name": "No Id"},         # no id
        {"student_id": "S1", "name": ""},            # no name
        {"student_id": "S2", "name": 123},           # name is not text
        {"student_id": "S3", "name": "Carol"},       # good row
    ])
    service = StudentService(storage)
    assert [s["student_id"] for s in service.all()] == ["S3"]


def test_init_skips_duplicate_ids_and_keeps_first(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [
        {"student_id": "S1", "name": "Alice"},
        {"student_id": "s1", "name": "Someone Else"},
    ])
    service = StudentService(storage)
    assert len(service.all()) == 1
    assert service.get("S1")["name"] == "Alice"


def test_init_missing_email_is_empty_string(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [{"student_id": "S1", "name": "Alice"}])
    service = StudentService(storage)
    assert service.get("S1")["email"] == ""


def test_init_email_that_is_not_text_becomes_empty(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [
        {"student_id": "S1", "name": "Alice", "email": 12345},
    ])
    service = StudentService(storage)
    assert service.get("S1")["email"] == ""


def test_init_normalizes_comma_separated_completed_courses(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", [
        {"student_id": "S1", "name": "Alice", "completed_courses": "CS101"},
    ])
    service = StudentService(storage)
    assert service.get("S1")["completed_courses"] == ["CS101"]


# ---------- add() ----------
def test_add_normal_returns_student(tmp_path):
    _, service = make_service(tmp_path)
    student = service.add("S1", "Alice")
    assert student["student_id"] == "S1"
    assert student["name"] == "Alice"
    assert student["email"] == ""
    assert student["completed_courses"] == []


def test_admission_year_estimates_level_from_central_academic_year(tmp_path):
    _, service = make_service(tmp_path)
    student = service.add("S1", first_name="Alex", last_name="Student",
                          admission_year=2025)
    assert student["admission_year"] == 2025
    assert student["year_level"] == "Second Year"
    assert student["cohort_period"] == ""


def test_missing_academic_year_setting_does_not_estimate_level(tmp_path):
    storage = JsonStorage(str(tmp_path))
    service = StudentService(storage, current_academic_year=None)
    student = service.add("S1", first_name="Alex", last_name="Student",
                          admission_year=2025)
    assert student["year_level"] == ""


def test_add_cleans_id_and_name(tmp_path):
    _, service = make_service(tmp_path)
    student = service.add("  s1  ", "  Alice  ")
    assert student["student_id"] == "S1"
    assert student["name"] == "Alice"


def test_add_saves_email(tmp_path):
    _, service = make_service(tmp_path)
    student = service.add("S1", "Alice", "  alice@example.com  ")
    assert student["email"] == "alice@example.com"


def test_add_none_email_becomes_empty(tmp_path):
    _, service = make_service(tmp_path)
    student = service.add("S1", "Alice", None)
    assert student["email"] == ""


def test_add_with_completed_courses(tmp_path):
    _, service = make_service(tmp_path)
    student = service.add("S1", "Alice", completed=["cs101", "MA101"])
    assert sorted(student["completed_courses"]) == ["CS101", "MA101"]


def test_add_ignores_blank_completed_courses(tmp_path):
    _, service = make_service(tmp_path)
    student = service.add("S1", "Alice", completed=["cs101", "", None, "   "])
    assert student["completed_courses"] == ["CS101"]


def test_add_saves_to_json(tmp_path):
    storage, service = make_service(tmp_path)
    service.add("S1", "Alice", "alice@example.com")
    rows = storage.load("students.json", [])
    assert len(rows) == 1
    assert rows[0]["student_id"] == "S1"
    assert rows[0]["name"] == "Alice"
    assert rows[0]["email"] == "alice@example.com"


def test_add_survives_reopening_the_service(tmp_path):
    storage, service = make_service(tmp_path)
    service.add("S1", "Alice")
    reopened = StudentService(storage)
    assert reopened.get("S1")["name"] == "Alice"


def test_add_empty_id_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="required"):
        service.add("", "Alice")


def test_add_none_id_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="required"):
        service.add(None, "Alice")


def test_add_empty_name_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="required"):
        service.add("S1", "   ")


def test_add_none_name_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="required"):
        service.add("S1", None)


def test_add_duplicate_id_raises(tmp_path):
    _, service = make_service(tmp_path)
    service.add("S1", "Alice")
    with pytest.raises(ValueError, match="already exists"):
        service.add("S1", "Someone Else")


def test_add_duplicate_id_with_different_case_raises(tmp_path):
    _, service = make_service(tmp_path)
    service.add("S1", "Alice")
    with pytest.raises(ValueError, match="already exists"):
        service.add("s1", "Someone Else")


def test_add_duplicate_keeps_original(tmp_path):
    _, service = make_service(tmp_path)
    service.add("S1", "Alice")
    with pytest.raises(ValueError):
        service.add("S1", "Someone Else")
    assert service.get("S1")["name"] == "Alice"
    assert len(service.all()) == 1


# ---------- add_completed_course() ----------
def test_add_completed_course_normal(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.add_completed_course("S2", "CS101")
    assert service.get("S2")["completed_courses"] == ["CS101"]


def test_add_completed_course_cleans_ids(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.add_completed_course(" s2 ", " cs101 ")
    assert service.get("S2")["completed_courses"] == ["CS101"]


def test_add_completed_course_multiple_courses(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.add_completed_course("S2", "CS101")
    service.add_completed_course("S2", "MA101")
    assert sorted(service.get("S2")["completed_courses"]) == ["CS101", "MA101"]


def test_add_completed_course_same_course_twice_stored_once(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.add_completed_course("S2", "CS101")
    service.add_completed_course("S2", "CS101")
    assert service.get("S2")["completed_courses"] == ["CS101"]


def test_add_completed_course_only_affects_that_student(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.add_completed_course("S2", "CS101")
    assert service.get("S3")["completed_courses"] == []


def test_add_completed_course_saves_to_json(tmp_path):
    storage, service = make_sample_service(tmp_path)
    service.add_completed_course("S2", "CS101")
    reopened = StudentService(storage)
    assert reopened.get("S2")["completed_courses"] == ["CS101"]


def test_add_completed_course_empty_student_id_raises(tmp_path):
    _, service = make_sample_service(tmp_path)
    with pytest.raises(ValueError, match="required"):
        service.add_completed_course("", "CS101")


def test_add_completed_course_empty_course_code_raises(tmp_path):
    _, service = make_sample_service(tmp_path)
    with pytest.raises(ValueError, match="required"):
        service.add_completed_course("S2", "")


def test_add_completed_course_none_values_raise(tmp_path):
    _, service = make_sample_service(tmp_path)
    with pytest.raises(ValueError, match="required"):
        service.add_completed_course(None, None)


def test_add_completed_course_student_not_found_raises(tmp_path):
    _, service = make_sample_service(tmp_path)
    with pytest.raises(ValueError, match="not found"):
        service.add_completed_course("MISSING", "CS101")


# ---------- remove() ----------
def test_remove_normal(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.remove("S2")
    assert service.get("S2") is None
    assert len(service.all()) == 2


def test_remove_keeps_other_students(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.remove("S2")
    assert service.get("S1") is not None
    assert service.get("S3") is not None


def test_remove_accepts_lowercase_id(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.remove("s2")
    assert service.get("S2") is None


def test_remove_saves_to_json(tmp_path):
    storage, service = make_sample_service(tmp_path)
    service.remove("S2")
    ids = [row["student_id"] for row in storage.load("students.json", [])]
    assert "S2" not in ids
    assert StudentService(storage).get("S2") is None


def test_remove_not_found_raises(tmp_path):
    _, service = make_sample_service(tmp_path)
    with pytest.raises(ValueError, match="not found"):
        service.remove("MISSING")


def test_remove_none_raises(tmp_path):
    _, service = make_sample_service(tmp_path)
    with pytest.raises(ValueError, match="not found"):
        service.remove(None)


def test_remove_twice_raises_the_second_time(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.remove("S2")
    with pytest.raises(ValueError, match="not found"):
        service.remove("S2")


# ---------- get() ----------
def test_get_found(tmp_path):
    _, service = make_sample_service(tmp_path)
    student = service.get("S1")
    assert student["student_id"] == "S1"
    assert student["name"] == "Alice"
    assert student["email"] == "alice@example.com"
    assert student["completed_courses"] == ["CS101"]


def test_get_cleans_id(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.get("  s1 ")["student_id"] == "S1"


def test_get_not_found_returns_none(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.get("MISSING") is None


def test_get_none_returns_none(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.get(None) is None


def test_get_returns_a_copy_of_completed_courses(tmp_path):
    _, service = make_sample_service(tmp_path)
    student = service.get("S1")
    student["completed_courses"].append("HACKED")
    assert service.get("S1")["completed_courses"] == ["CS101"]


# ---------- all() ----------
def test_all_empty(tmp_path):
    _, service = make_service(tmp_path)
    assert service.all() == []


def test_all_returns_every_student(tmp_path):
    _, service = make_sample_service(tmp_path)
    ids = [student["student_id"] for student in service.all()]
    assert sorted(ids) == ["S1", "S2", "S3"]


def test_all_updates_after_add_and_remove(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.add("S4", "Dan")
    service.remove("S1")
    ids = [student["student_id"] for student in service.all()]
    assert sorted(ids) == ["S2", "S3", "S4"]


# ---------- search() ----------
def test_search_by_id_found(tmp_path):
    _, service = make_sample_service(tmp_path)
    result = service.search("S1")
    assert result["student_id"] == "S1"
    assert result["name"] == "Alice"


def test_search_by_id_accepts_lowercase(tmp_path):
    _, service = make_sample_service(tmp_path)
    result = service.search("s1")
    assert result["student_id"] == "S1"


def test_search_by_id_ignores_extra_spaces(tmp_path):
    _, service = make_sample_service(tmp_path)
    result = service.search("  S1  ")
    assert result["student_id"] == "S1"


def test_search_by_name_found(tmp_path):
    _, service = make_sample_service(tmp_path)
    results = as_list(service.search("Alice"))
    assert "S1" in [student["student_id"] for student in results]


def test_search_not_found(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert not service.search("zzzzzz")


def test_search_empty_query_returns_none(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.search("") is None


def test_search_blank_query_returns_none(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.search("   ") is None


def test_search_none_query_returns_none(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.search(None) is None


def test_search_empty_service(tmp_path):
    _, service = make_service(tmp_path)
    assert not service.search("S1")
