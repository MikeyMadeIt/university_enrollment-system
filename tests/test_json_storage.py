import json
from pathlib import Path

from storage.json_storage import JsonStorage


# ---------- SAMPLE DATASET ----------
# tmp_path is a throwaway folder from pytest, so the real data/ folder is never touched.
SAMPLE_STUDENTS = {
    "S1": {"name": "Juan Dela Cruz", "completed_courses": ["CS101"]},
    "S2": {"name": "Maria Santos", "completed_courses": []},
}
SAMPLE_COURSES = {
    "CS101": {"title": "Intro", "capacity": 30, "prerequisites": []},
    "CS102": {"title": "Data Structures", "capacity": 25, "prerequisites": ["CS101"]},
}
SAMPLE_ENROLLMENTS = [
    {"student_id": "S1", "course_code": "CS102", "timestamp": "2026-11-01"},
    {"student_id": "S2", "course_code": "CS101", "timestamp": "2026-11-02"},
]


def write_raw(folder, filename, text):
    """Put any text (even broken JSON) straight into a file."""
    (Path(folder) / filename).write_text(text, encoding="utf-8")


# ---------- __init__ ----------
def test_init_keeps_the_folder_as_a_path(tmp_path):
    storage = JsonStorage(str(tmp_path))
    assert storage.data_dir == tmp_path


def test_init_accepts_a_path_object(tmp_path):
    storage = JsonStorage(tmp_path)
    assert storage.data_dir == tmp_path


def test_init_creates_missing_folder(tmp_path):
    folder = tmp_path / "new_data"
    assert not folder.exists()
    JsonStorage(str(folder))
    assert folder.is_dir()


def test_init_creates_nested_folders(tmp_path):
    folder = tmp_path / "a" / "b" / "c"
    JsonStorage(str(folder))
    assert folder.is_dir()


def test_init_works_if_folder_already_exists(tmp_path):
    JsonStorage(str(tmp_path))
    JsonStorage(str(tmp_path))  # second time must not crash
    assert tmp_path.is_dir()


def test_init_does_not_delete_existing_files(tmp_path):
    write_raw(tmp_path, "keep.json", "[1, 2, 3]")
    JsonStorage(str(tmp_path))
    assert (tmp_path / "keep.json").exists()


# ---------- _path() ----------
def test_path_joins_folder_and_filename(tmp_path):
    storage = JsonStorage(str(tmp_path))
    assert storage._path("students.json") == tmp_path / "students.json"


# ---------- save() ----------
def test_save_creates_the_file(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", SAMPLE_STUDENTS)
    assert (tmp_path / "students.json").exists()


def test_save_writes_valid_json(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", SAMPLE_STUDENTS)
    text = (tmp_path / "students.json").read_text(encoding="utf-8")
    assert json.loads(text) == SAMPLE_STUDENTS


def test_save_overwrites_old_content(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("data.json", [1, 2, 3])
    storage.save("data.json", [9])
    assert storage.load("data.json", []) == [9]


def test_save_is_indented_for_easy_reading(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", SAMPLE_STUDENTS)
    text = (tmp_path / "students.json").read_text(encoding="utf-8")
    assert "\n" in text
    assert "  " in text


def test_save_keeps_special_characters_readable(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", {"S1": {"name": "Muñoz"}})
    text = (tmp_path / "students.json").read_text(encoding="utf-8")
    assert "Muñoz" in text          # not saved as \u00f1
    assert "\\u" not in text


def test_save_empty_list_and_empty_dict(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("a.json", [])
    storage.save("b.json", {})
    assert storage.load("a.json", [1]) == []
    assert storage.load("b.json", {"x": 1}) == {}


# ---------- load(): normal ----------
def test_load_returns_saved_data(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", SAMPLE_STUDENTS)
    assert storage.load("students.json", {}) == SAMPLE_STUDENTS


def test_load_list_data(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("enrollments.json", SAMPLE_ENROLLMENTS)
    assert storage.load("enrollments.json", []) == SAMPLE_ENROLLMENTS


def test_load_without_default_returns_saved_data(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", SAMPLE_STUDENTS)
    assert storage.load("students.json") == SAMPLE_STUDENTS


def test_load_keeps_special_characters(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save("students.json", {"S1": {"name": "Muñoz"}})
    assert storage.load("students.json", {})["S1"]["name"] == "Muñoz"


def test_load_works_with_a_new_storage_object(tmp_path):
    JsonStorage(str(tmp_path)).save("students.json", SAMPLE_STUDENTS)
    reopened = JsonStorage(str(tmp_path))
    assert reopened.load("students.json", {}) == SAMPLE_STUDENTS


# ---------- load(): missing file ----------
def test_load_missing_file_returns_empty_list_default(tmp_path):
    storage = JsonStorage(str(tmp_path))
    assert storage.load("nope.json", []) == []


def test_load_missing_file_returns_empty_dict_default(tmp_path):
    storage = JsonStorage(str(tmp_path))
    assert storage.load("nope.json", {}) == {}


def test_load_missing_file_without_default_returns_empty_dict(tmp_path):
    storage = JsonStorage(str(tmp_path))
    assert storage.load("nope.json") == {}


def test_load_missing_file_returns_the_given_default(tmp_path):
    storage = JsonStorage(str(tmp_path))
    assert storage.load("nope.json", ["x"]) == ["x"]


def test_load_missing_file_does_not_create_it(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.load("nope.json", [])
    assert not (tmp_path / "nope.json").exists()


# ---------- load(): broken files ----------
def test_load_corrupt_json_returns_default(tmp_path):
    storage = JsonStorage(str(tmp_path))
    write_raw(tmp_path, "students.json", "{ this is not json")
    assert storage.load("students.json", {}) == {}


def test_load_corrupt_json_returns_list_default(tmp_path):
    storage = JsonStorage(str(tmp_path))
    write_raw(tmp_path, "enrollments.json", "[1, 2,")
    assert storage.load("enrollments.json", []) == []


def test_load_empty_file_returns_default(tmp_path):
    storage = JsonStorage(str(tmp_path))
    write_raw(tmp_path, "students.json", "")
    assert storage.load("students.json", {}) == {}


def test_load_corrupt_json_without_default_returns_empty_dict(tmp_path):
    storage = JsonStorage(str(tmp_path))
    write_raw(tmp_path, "students.json", "not json at all")
    assert storage.load("students.json") == {}


def test_load_path_that_is_a_folder_returns_default(tmp_path):
    storage = JsonStorage(str(tmp_path))
    (tmp_path / "students.json").mkdir()   # a folder with a file's name
    assert storage.load("students.json", {}) == {}


# ---------- load(): wrong shape ----------
def test_load_list_when_dict_expected_returns_default(tmp_path):
    storage = JsonStorage(str(tmp_path))
    write_raw(tmp_path, "students.json", "[1, 2, 3]")
    assert storage.load("students.json", {}) == {}


def test_load_dict_when_list_expected_returns_default(tmp_path):
    storage = JsonStorage(str(tmp_path))
    write_raw(tmp_path, "enrollments.json", '{"a": 1}')
    assert storage.load("enrollments.json", []) == []


def test_load_wrong_shape_without_default_returns_data_as_is(tmp_path):
    storage = JsonStorage(str(tmp_path))
    write_raw(tmp_path, "students.json", "[1, 2, 3]")
    assert storage.load("students.json") == [1, 2, 3]


# ---------- helpers: students ----------
def test_load_students_empty_when_no_file(tmp_path):
    storage = JsonStorage(str(tmp_path))
    assert storage.load_students() == {}


def test_save_and_load_students(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save_students(SAMPLE_STUDENTS)
    assert storage.load_students() == SAMPLE_STUDENTS


def test_save_students_uses_students_json(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save_students(SAMPLE_STUDENTS)
    assert (tmp_path / "students.json").exists()


def test_load_students_wrong_shape_returns_empty_dict(tmp_path):
    storage = JsonStorage(str(tmp_path))
    write_raw(tmp_path, "students.json", "[1, 2]")
    assert storage.load_students() == {}


# ---------- helpers: courses ----------
def test_load_courses_empty_when_no_file(tmp_path):
    storage = JsonStorage(str(tmp_path))
    assert storage.load_courses() == {}


def test_save_and_load_courses(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save_courses(SAMPLE_COURSES)
    assert storage.load_courses() == SAMPLE_COURSES


def test_save_courses_uses_courses_json(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save_courses(SAMPLE_COURSES)
    assert (tmp_path / "courses.json").exists()


def test_load_courses_wrong_shape_returns_empty_dict(tmp_path):
    storage = JsonStorage(str(tmp_path))
    write_raw(tmp_path, "courses.json", "[1, 2]")
    assert storage.load_courses() == {}


# ---------- helpers: enrollments ----------
def test_load_enrollments_empty_when_no_file(tmp_path):
    storage = JsonStorage(str(tmp_path))
    assert storage.load_enrollments() == []


def test_save_and_load_enrollments(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save_enrollments(SAMPLE_ENROLLMENTS)
    assert storage.load_enrollments() == SAMPLE_ENROLLMENTS


def test_save_enrollments_uses_enrollments_json(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save_enrollments(SAMPLE_ENROLLMENTS)
    assert (tmp_path / "enrollments.json").exists()


def test_load_enrollments_wrong_shape_returns_empty_list(tmp_path):
    storage = JsonStorage(str(tmp_path))
    write_raw(tmp_path, "enrollments.json", '{"a": 1}')
    assert storage.load_enrollments() == []


# ---------- files do not mix ----------
def test_students_courses_and_enrollments_are_saved_separately(tmp_path):
    storage = JsonStorage(str(tmp_path))
    storage.save_students(SAMPLE_STUDENTS)
    storage.save_courses(SAMPLE_COURSES)
    storage.save_enrollments(SAMPLE_ENROLLMENTS)
    assert storage.load_students() == SAMPLE_STUDENTS
    assert storage.load_courses() == SAMPLE_COURSES
    assert storage.load_enrollments() == SAMPLE_ENROLLMENTS
