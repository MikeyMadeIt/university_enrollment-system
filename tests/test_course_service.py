import pytest

from services.course_service import CourseService
from storage.json_storage import JsonStorage


# ---------- SAMPLE DATASET ----------
# tmp_path is a throwaway folder from pytest, so the real data/ folder is never touched.
def make_service(tmp_path):
    storage = JsonStorage(str(tmp_path))
    return storage, CourseService(storage)


def make_sample_service(tmp_path):
    storage, service = make_service(tmp_path)
    service.add("CS101", "Intro to Programming", 30)
    service.add("CS102", "Data Structures", 25, ["CS101"])
    service.add("CS201", "Algorithms", 20, ["CS102"])
    return storage, service


# ---------- __init__ (loading from courses.json) ----------
def test_init_with_no_saved_courses_is_empty(tmp_path):
    _, service = make_service(tmp_path)
    assert service.all() == []


def test_init_loads_saved_courses(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("courses.json", [{
        "course_code": "CS101", "title": "Intro", "capacity": 2,
        "prerequisites": [],
    }])
    service = CourseService(storage)
    assert service.get("CS101")["title"] == "Intro"
    assert service.get("CS101")["capacity"] == 2


def test_init_accepts_code_and_name_keys(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("courses.json", [{"code": "cs101", "name": "Intro", "capacity": 5}])
    service = CourseService(storage)
    assert service.get("CS101")["title"] == "Intro"


def test_init_normalizes_code_and_prerequisites(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("courses.json", [
        {"course_code": " cs101 ", "title": " Intro ", "capacity": 3,
         "prerequisites": []},
        {"course_code": "cs102", "title": "Data", "capacity": 3,
         "prerequisites": [" cs101 "]},
    ])
    service = CourseService(storage)
    assert service.get("CS101")["title"] == "Intro"
    assert service.get("CS102")["prerequisites"] == ["CS101"]


def test_init_skips_malformed_rows(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("courses.json", [
        None,                                                   # not a dict
        {"course_code": "", "title": "No Code", "capacity": 5},  # no code
        {"course_code": "A1", "title": "", "capacity": 5},       # no title
        {"course_code": "A2", "title": "Bad Cap", "capacity": "abc"},
        {"course_code": "A3", "title": "Zero Cap", "capacity": 0},
        {"course_code": "A4", "title": "Negative Cap", "capacity": -5},
        {"course_code": "GOOD", "title": "Good Course", "capacity": 5},
    ])
    service = CourseService(storage)
    assert [c["course_code"] for c in service.all()] == ["GOOD"]


def test_init_normalizes_comma_separated_prerequisites(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("courses.json", [{
        "course_code": "CS101", "title": "Intro", "capacity": 5,
        "prerequisites": "CS100",
    }])
    service = CourseService(storage)
    assert service.get("CS101")["prerequisites"] == ["CS100"]


# ---------- add() ----------
def test_add_normal_returns_course(tmp_path):
    _, service = make_service(tmp_path)
    course = service.add("CS101", "Intro", 30)
    assert course["course_code"] == "CS101"
    assert course["title"] == "Intro"
    assert course["capacity"] == 30
    assert course["prerequisites"] == []
    assert course["enrolled"] == []


def test_add_cleans_code_and_title(tmp_path):
    _, service = make_service(tmp_path)
    course = service.add("  cs101  ", "  Intro  ", 30)
    assert course["course_code"] == "CS101"
    assert course["title"] == "Intro"


def test_add_accepts_capacity_as_text_number(tmp_path):
    _, service = make_service(tmp_path)
    assert service.add("CS101", "Intro", "30")["capacity"] == 30


def test_add_with_prerequisite(tmp_path):
    _, service = make_service(tmp_path)
    service.add("CS101", "Intro", 30)
    course = service.add("CS102", "Data Structures", 25, ["cs101"])
    assert course["prerequisites"] == ["CS101"]


def test_add_removes_duplicate_prerequisites(tmp_path):
    _, service = make_service(tmp_path)
    service.add("CS101", "Intro", 30)
    course = service.add("CS102", "Data Structures", 25, ["CS101", "cs101"])
    assert course["prerequisites"] == ["CS101"]


def test_add_saves_to_json(tmp_path):
    storage, service = make_service(tmp_path)
    service.add("CS101", "Intro", 30)
    rows = storage.load("courses.json", [])
    assert rows == [{
        "course_code": "CS101", "title": "Intro",
        "capacity": 30, "prerequisites": [], "enrolled": [],
    }]


def test_add_survives_reopening_the_service(tmp_path):
    storage, service = make_service(tmp_path)
    service.add("CS101", "Intro", 30)
    reopened = CourseService(storage)
    assert reopened.get("CS101")["title"] == "Intro"


def test_add_empty_code_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="required"):
        service.add("", "Intro", 30)


def test_add_none_code_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="required"):
        service.add(None, "Intro", 30)


def test_add_empty_title_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="required"):
        service.add("CS101", "   ", 30)


def test_add_capacity_not_a_number_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="integer"):
        service.add("CS101", "Intro", "abc")


def test_add_capacity_zero_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="positive"):
        service.add("CS101", "Intro", 0)


def test_add_capacity_negative_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="positive"):
        service.add("CS101", "Intro", -5)


def test_add_own_prerequisite_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="own prerequisite"):
        service.add("CS101", "Intro", 30, ["CS101"])


def test_add_missing_prerequisite_raises(tmp_path):
    _, service = make_service(tmp_path)
    with pytest.raises(ValueError, match="does not exist"):
        service.add("CS102", "Data Structures", 25, ["CS101"])


def test_add_duplicate_course_raises(tmp_path):
    _, service = make_service(tmp_path)
    service.add("CS101", "Intro", 30)
    with pytest.raises(ValueError, match="already exists"):
        service.add("CS101", "Another", 10)


def test_add_duplicate_course_keeps_original(tmp_path):
    _, service = make_service(tmp_path)
    service.add("CS101", "Intro", 30)
    with pytest.raises(ValueError):
        service.add("CS101", "Another", 10)
    assert service.get("CS101")["title"] == "Intro"


# ---------- remove() ----------
def test_remove_normal(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.remove("CS201")  # nothing depends on it
    assert service.get("CS201") is None


def test_remove_saves_to_json(tmp_path):
    storage, service = make_sample_service(tmp_path)
    service.remove("CS201")
    codes = [row["course_code"] for row in storage.load("courses.json", [])]
    assert "CS201" not in codes
    assert CourseService(storage).get("CS201") is None


def test_remove_accepts_lowercase_code(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.remove("cs201")
    assert service.get("CS201") is None


def test_remove_not_found_raises(tmp_path):
    _, service = make_sample_service(tmp_path)
    with pytest.raises(ValueError, match="not found"):
        service.remove("XXX999")


def test_remove_course_that_is_a_prerequisite_raises(tmp_path):
    _, service = make_sample_service(tmp_path)
    with pytest.raises(ValueError, match="is a prerequisite for"):
        service.remove("CS101")  # CS102 needs it
    assert service.get("CS101") is not None


def test_remove_course_with_enrolled_students_raises(tmp_path):
    _, service = make_sample_service(tmp_path)
    service.courses.enroll_student("CS201", "2024-001")
    with pytest.raises(ValueError, match="still has enrolled students"):
        service.remove("CS201")
    assert service.get("CS201") is not None


# ---------- has_dependents() ----------
def test_has_dependents_true(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.has_dependents("CS101") is True


def test_has_dependents_false(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.has_dependents("CS201") is False


def test_has_dependents_accepts_lowercase_code(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.has_dependents("cs101") is True


def test_has_dependents_unknown_course(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.has_dependents("XXX999") is False


# ---------- get() ----------
def test_get_found(tmp_path):
    _, service = make_sample_service(tmp_path)
    course = service.get("CS102")
    assert course["course_code"] == "CS102"
    assert course["title"] == "Data Structures"
    assert course["name"] == "Data Structures"
    assert course["capacity"] == 25
    assert course["prerequisites"] == ["CS101"]
    assert course["enrolled"] == []


def test_get_cleans_code(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.get("  cs101 ")["course_code"] == "CS101"


def test_get_not_found_returns_none(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.get("XXX999") is None


def test_get_none_returns_none(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.get(None) is None


# ---------- all() ----------
def test_all_returns_every_course(tmp_path):
    _, service = make_sample_service(tmp_path)
    codes = [course["course_code"] for course in service.all()]
    assert sorted(codes) == ["CS101", "CS102", "CS201"]


def test_all_empty(tmp_path):
    _, service = make_service(tmp_path)
    assert service.all() == []


# ---------- search() ----------
def test_search_finds_course_by_title_word(tmp_path):
    _, service = make_sample_service(tmp_path)
    results = service.search("Structures")
    assert "CS102" in [course["course_code"] for course in results]


def test_search_no_match_returns_empty(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.search("zzzzzz") == []


def test_search_empty_keyword_returns_empty(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.search("") == []


def test_search_blank_keyword_returns_empty(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.search("   ") == []


def test_search_none_keyword_returns_empty(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.search(None) == []


# ---------- prerequisite_graph() ----------
def test_prerequisite_graph_runs(tmp_path):
    _, service = make_sample_service(tmp_path)
    assert service.prerequisite_graph() is not None


# ---------- prerequisite_order() ----------
def test_prerequisite_order_follows_prerequisites(tmp_path):
    _, service = make_sample_service(tmp_path)
    # CS101 -> CS102 -> CS201
    assert service.prerequisite_order() == ["CS101", "CS102", "CS201"]
