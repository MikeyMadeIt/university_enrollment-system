import copy

import pytest

from algorithms.searching import (
    linear_search_by_id,
    linear_search_by_name,
    linear_search_students,
    search_courses_by_keyword,
)


# ---------- SAMPLE DATASET ----------
def make_sample_students_list():
    return [
        {"student_id": "S1", "name": "Alice Reyes"},
        {"student_id": "S2", "name": "Bob Santos"},
        {"student_id": "S3", "name": "Carol Cruz"},
    ]


def make_sample_students_dict():
    return {
        "S1": {"name": "Alice Reyes", "completed_courses": set()},
        "S2": {"name": "Bob Santos", "completed_courses": set()},
        "S3": {"name": "Carol Cruz", "completed_courses": set()},
    }


def make_sample_courses():
    return {
        "CS101": {"name": "Intro to Programming", "capacity": 30},
        "CS102": {"name": "Data Structures", "capacity": 25},
        "CS201": {"name": "Algorithms", "capacity": 20},
        "CS301": {"name": "Advanced Programming", "capacity": 15},
    }


# ---------- linear_search_by_name(): normal ----------
def test_search_by_name_found():
    records = make_sample_students_list()
    result = linear_search_by_name(records, "Bob Santos")
    assert result == {"student_id": "S2", "name": "Bob Santos"}


def test_search_by_name_returns_the_same_record_object():
    records = make_sample_students_list()
    result = linear_search_by_name(records, "Bob Santos")
    assert result is records[1]


def test_search_by_name_ignores_uppercase_and_lowercase():
    records = make_sample_students_list()
    assert linear_search_by_name(records, "bob santos")["student_id"] == "S2"
    assert linear_search_by_name(records, "BOB SANTOS")["student_id"] == "S2"
    assert linear_search_by_name(records, "bOb sAnToS")["student_id"] == "S2"


def test_search_by_name_finds_first_record():
    records = make_sample_students_list()
    assert linear_search_by_name(records, "Alice Reyes")["student_id"] == "S1"


def test_search_by_name_finds_last_record():
    records = make_sample_students_list()
    assert linear_search_by_name(records, "Carol Cruz")["student_id"] == "S3"


def test_search_by_name_duplicate_names_returns_the_first():
    records = [
        {"student_id": "S1", "name": "Alex Lim"},
        {"student_id": "S2", "name": "Alex Lim"},
    ]
    assert linear_search_by_name(records, "Alex Lim")["student_id"] == "S1"


# ---------- linear_search_by_name(): not found / edge cases ----------
def test_search_by_name_not_found_returns_none():
    records = make_sample_students_list()
    assert linear_search_by_name(records, "Nobody Here") is None


def test_search_by_name_needs_the_full_name():
    records = make_sample_students_list()
    assert linear_search_by_name(records, "Alice") is None


def test_search_by_name_empty_list_returns_none():
    assert linear_search_by_name([], "Alice Reyes") is None


def test_search_by_name_empty_search_returns_none():
    records = make_sample_students_list()
    assert linear_search_by_name(records, "") is None


def test_search_by_name_does_not_remove_extra_spaces():
    records = make_sample_students_list()
    assert linear_search_by_name(records, " Alice Reyes ") is None


def test_search_by_name_record_without_name_raises_error():
    records = [{"student_id": "S1"}]
    with pytest.raises(KeyError):
        linear_search_by_name(records, "Alice Reyes")


def test_search_by_name_does_not_change_the_records():
    records = make_sample_students_list()
    linear_search_by_name(records, "Bob Santos")
    assert records == make_sample_students_list()


def test_student_search_matches_partial_id_case_insensitively():
    records = [
        {"student_id": "25-0542", "first_name": "Felix", "last_name": "Carillo"},
        {"student_id": "25-0543", "first_name": "Michael", "last_name": "Ricamata"},
    ]
    assert [row["student_id"] for row in linear_search_students(records, "0543")] == [
        "25-0543"
    ]


def test_student_search_keeps_exact_id_priority_over_partial_ids():
    records = [
        {"student_id": "S1", "first_name": "Sam", "last_name": "Lee"},
        {"student_id": "S10", "first_name": "Samantha", "last_name": "Lim"},
    ]
    assert [row["student_id"] for row in linear_search_students(records, "s1")] == ["S1"]


# ---------- linear_search_by_id() ----------
def test_search_by_id_found():
    records = make_sample_students_dict()
    result = linear_search_by_id(records, "S2")
    assert result["name"] == "Bob Santos"


def test_search_by_id_returns_the_same_record_object():
    records = make_sample_students_dict()
    assert linear_search_by_id(records, "S2") is records["S2"]


def test_search_by_id_not_found_returns_none():
    records = make_sample_students_dict()
    assert linear_search_by_id(records, "S99") is None


def test_search_by_id_empty_dictionary_returns_none():
    assert linear_search_by_id({}, "S1") is None


def test_search_by_id_is_case_sensitive():
    records = make_sample_students_dict()
    assert linear_search_by_id(records, "s1") is None


def test_search_by_id_empty_id_returns_none():
    records = make_sample_students_dict()
    assert linear_search_by_id(records, "") is None


def test_search_by_id_none_returns_none():
    records = make_sample_students_dict()
    assert linear_search_by_id(records, None) is None


def test_search_by_id_does_not_change_the_records():
    records = make_sample_students_dict()
    linear_search_by_id(records, "S1")
    assert records == make_sample_students_dict()


# ---------- search_courses_by_keyword(): normal ----------
def test_keyword_search_finds_a_course():
    courses = make_sample_courses()
    results = search_courses_by_keyword(courses, "Data")
    assert [code for code, info in results] == ["CS102"]


def test_keyword_search_returns_code_and_info_pairs():
    courses = make_sample_courses()
    results = search_courses_by_keyword(courses, "Data")
    code, info = results[0]
    assert code == "CS102"
    assert info is courses["CS102"]
    assert info["name"] == "Data Structures"


def test_keyword_search_ignores_uppercase_and_lowercase():
    courses = make_sample_courses()
    assert [c for c, _ in search_courses_by_keyword(courses, "data")] == ["CS102"]
    assert [c for c, _ in search_courses_by_keyword(courses, "DATA")] == ["CS102"]


def test_keyword_search_matches_part_of_a_word():
    courses = make_sample_courses()
    assert [c for c, _ in search_courses_by_keyword(courses, "struct")] == ["CS102"]


def test_keyword_search_matches_a_phrase():
    courses = make_sample_courses()
    assert [c for c, _ in search_courses_by_keyword(courses, "data struct")] == ["CS102"]


def test_keyword_search_returns_every_match_in_order():
    courses = make_sample_courses()
    results = search_courses_by_keyword(courses, "programming")
    assert [code for code, info in results] == ["CS101", "CS301"]


def test_keyword_search_returns_a_list():
    courses = make_sample_courses()
    assert isinstance(search_courses_by_keyword(courses, "Data"), list)


# ---------- search_courses_by_keyword(): not found / edge cases ----------
def test_keyword_search_no_match_returns_empty_list():
    courses = make_sample_courses()
    assert search_courses_by_keyword(courses, "zzzzzz") == []


def test_keyword_search_empty_courses_returns_empty_list():
    assert search_courses_by_keyword({}, "Data") == []


def test_keyword_search_only_looks_at_the_name_not_the_code():
    courses = make_sample_courses()
    assert search_courses_by_keyword(courses, "CS101") == []


def test_keyword_search_empty_keyword_matches_every_course():
    # "" is inside every name, so nothing is filtered out.
    # (CourseService.search blocks empty keywords before they reach here.)
    courses = make_sample_courses()
    results = search_courses_by_keyword(courses, "")
    assert [code for code, info in results] == ["CS101", "CS102", "CS201", "CS301"]


def test_keyword_search_course_without_name_raises_error():
    courses = {"CS101": {"capacity": 30}}
    with pytest.raises(KeyError):
        search_courses_by_keyword(courses, "Intro")


def test_keyword_search_does_not_change_the_courses():
    courses = make_sample_courses()
    before = copy.deepcopy(courses)
    search_courses_by_keyword(courses, "Programming")
    assert courses == before
