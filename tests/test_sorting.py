import pytest

from algorithms.sorting import bubble_sort_by_name, bubble_sort_courses_by_capacity
from data_structures.course_dictionary import CourseDictionary


# ---------- SAMPLE DATASET ----------
# Deliberately NOT in order, so the sorting tests really prove something.
def make_sample_students():
    return [
        {"student_id": "S3", "name": "Carol Cruz"},
        {"student_id": "S1", "name": "Alice Reyes"},
        {"student_id": "S2", "name": "Bob Santos"},
    ]


# Courses are (code, info) pairs, the same shape as courses_dict.items().
def make_sample_courses():
    return [
        ("CS101", {"name": "Intro to Programming", "capacity": 30}),
        ("CS102", {"name": "Data Structures", "capacity": 25}),
        ("CS201", {"name": "Algorithms", "capacity": 20}),
        ("CS301", {"name": "Advanced Programming", "capacity": 15}),
    ]


def names(records):
    return [record["name"] for record in records]


def codes(courses):
    return [code for code, info in courses]


# ---------- bubble_sort_by_name(): normal ----------
def test_sort_by_name_puts_names_in_a_to_z_order():
    result = bubble_sort_by_name(make_sample_students())
    assert names(result) == ["Alice Reyes", "Bob Santos", "Carol Cruz"]


def test_sort_by_name_keeps_each_record_together():
    result = bubble_sort_by_name(make_sample_students())
    assert result[0] == {"student_id": "S1", "name": "Alice Reyes"}
    assert result[2] == {"student_id": "S3", "name": "Carol Cruz"}


def test_sort_by_name_ignores_uppercase_and_lowercase():
    records = [{"name": "bob"}, {"name": "Alice"}, {"name": "carol"}]
    assert names(bubble_sort_by_name(records)) == ["Alice", "bob", "carol"]


def test_sort_by_name_keeps_the_original_capital_letters():
    records = [{"name": "BOB"}, {"name": "alice"}]
    assert names(bubble_sort_by_name(records)) == ["alice", "BOB"]


def test_sort_by_name_already_sorted_stays_the_same():
    records = [{"name": "Alice"}, {"name": "Bob"}, {"name": "Carol"}]
    assert names(bubble_sort_by_name(records)) == ["Alice", "Bob", "Carol"]


def test_sort_by_name_reverse_order():
    records = [{"name": "Carol"}, {"name": "Bob"}, {"name": "Alice"}]
    assert names(bubble_sort_by_name(records)) == ["Alice", "Bob", "Carol"]


def test_sort_by_name_sorts_by_text_not_by_number():
    # "S10" comes before "S2" because text is compared character by character
    records = [{"name": "S2"}, {"name": "S10"}, {"name": "S1"}]
    assert names(bubble_sort_by_name(records)) == ["S1", "S10", "S2"]


def test_sort_by_name_works_with_the_report_service_shape():
    # ReportService sorts items shaped like {"name": ..., "row": {...}}
    entries = [
        {"name": "Carol", "row": {"student_id": "S3"}},
        {"name": "Alice", "row": {"student_id": "S1"}},
    ]
    result = bubble_sort_by_name(entries)
    assert [entry["row"]["student_id"] for entry in result] == ["S1", "S3"]


# ---------- bubble_sort_by_name(): edge cases ----------
def test_sort_by_name_empty_list():
    assert bubble_sort_by_name([]) == []


def test_sort_by_name_single_record():
    records = [{"name": "Alice"}]
    assert bubble_sort_by_name(records) == [{"name": "Alice"}]


def test_sort_by_name_two_records_swapped():
    records = [{"name": "Bob"}, {"name": "Alice"}]
    assert names(bubble_sort_by_name(records)) == ["Alice", "Bob"]


def test_sort_by_name_same_names_keep_their_original_order():
    records = [
        {"name": "Zed", "id": 0},
        {"name": "Alex", "id": 1},
        {"name": "Alex", "id": 2},
    ]
    result = bubble_sort_by_name(records)
    assert [record["id"] for record in result] == [1, 2, 0]


def test_sort_by_name_same_name_in_different_case_keeps_original_order():
    records = [{"name": "ALEX", "id": 1}, {"name": "alex", "id": 2}]
    result = bubble_sort_by_name(records)
    assert [record["id"] for record in result] == [1, 2]


def test_sort_by_name_record_without_name_raises_error():
    records = [{"name": "Alice"}, {"student_id": "S2"}]
    with pytest.raises(KeyError):
        bubble_sort_by_name(records)


# ---------- bubble_sort_by_name(): original list is safe ----------
def test_sort_by_name_does_not_change_the_original_list():
    records = make_sample_students()
    bubble_sort_by_name(records)
    assert names(records) == ["Carol Cruz", "Alice Reyes", "Bob Santos"]


def test_sort_by_name_returns_a_new_list():
    records = make_sample_students()
    assert bubble_sort_by_name(records) is not records


def test_sort_by_name_keeps_the_same_records():
    records = make_sample_students()
    result = bubble_sort_by_name(records)
    assert len(result) == len(records)
    for record in records:
        assert any(item is record for item in result)


def test_sort_by_name_sorting_twice_gives_the_same_result():
    once = bubble_sort_by_name(make_sample_students())
    twice = bubble_sort_by_name(once)
    assert once == twice


# ---------- bubble_sort_courses_by_capacity(): normal ----------
def test_sort_by_capacity_smallest_first():
    result = bubble_sort_courses_by_capacity(make_sample_courses())
    assert codes(result) == ["CS301", "CS201", "CS102", "CS101"]


def test_sort_by_capacity_capacities_are_in_order():
    result = bubble_sort_courses_by_capacity(make_sample_courses())
    capacities = [info["capacity"] for code, info in result]
    assert capacities == [15, 20, 25, 30]


def test_sort_by_capacity_keeps_each_course_together():
    result = bubble_sort_courses_by_capacity(make_sample_courses())
    assert result[0] == ("CS301", {"name": "Advanced Programming", "capacity": 15})


def test_sort_by_capacity_already_sorted_stays_the_same():
    courses = [
        ("A", {"capacity": 1}),
        ("B", {"capacity": 2}),
        ("C", {"capacity": 3}),
    ]
    assert codes(bubble_sort_courses_by_capacity(courses)) == ["A", "B", "C"]


def test_sort_by_capacity_includes_zero_capacity_first():
    courses = [("A", {"capacity": 5}), ("B", {"capacity": 0}), ("C", {"capacity": 3})]
    assert codes(bubble_sort_courses_by_capacity(courses)) == ["B", "C", "A"]


def test_sort_by_capacity_sorts_by_number_not_text():
    # as numbers 9 < 10 (as text, "10" would come first)
    courses = [("A", {"capacity": 10}), ("B", {"capacity": 9})]
    assert codes(bubble_sort_courses_by_capacity(courses)) == ["B", "A"]


def test_sort_by_capacity_works_with_a_real_course_dictionary():
    course_dict = CourseDictionary()
    course_dict.add_course("CS101", "Intro", 30)
    course_dict.add_course("CS102", "Data Structures", 10)
    course_dict.add_course("CS201", "Algorithms", 20)

    pairs = list(course_dict.get_all_courses().items())
    result = bubble_sort_courses_by_capacity(pairs)
    assert codes(result) == ["CS102", "CS201", "CS101"]


# ---------- bubble_sort_courses_by_capacity(): edge cases ----------
def test_sort_by_capacity_empty_list():
    assert bubble_sort_courses_by_capacity([]) == []


def test_sort_by_capacity_single_course():
    courses = [("A", {"capacity": 5})]
    assert bubble_sort_courses_by_capacity(courses) == courses


def test_sort_by_capacity_same_capacity_keeps_original_order():
    courses = [
        ("B", {"capacity": 10}),
        ("A", {"capacity": 10}),
        ("C", {"capacity": 5}),
    ]
    assert codes(bubble_sort_courses_by_capacity(courses)) == ["C", "B", "A"]


def test_sort_by_capacity_course_without_capacity_raises_error():
    courses = [("A", {"capacity": 5}), ("B", {"name": "No Capacity"})]
    with pytest.raises(KeyError):
        bubble_sort_courses_by_capacity(courses)


# ---------- bubble_sort_courses_by_capacity(): original list is safe ----------
def test_sort_by_capacity_does_not_change_the_original_list():
    courses = make_sample_courses()
    bubble_sort_courses_by_capacity(courses)
    assert codes(courses) == ["CS101", "CS102", "CS201", "CS301"]


def test_sort_by_capacity_returns_a_new_list():
    courses = make_sample_courses()
    assert bubble_sort_courses_by_capacity(courses) is not courses


def test_sort_by_capacity_keeps_the_same_courses():
    courses = make_sample_courses()
    result = bubble_sort_courses_by_capacity(courses)
    assert len(result) == len(courses)
    for course in courses:
        assert any(item is course for item in result)
