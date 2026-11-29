import copy

import pytest

from algorithms.prerequisite_graph import build_prerequisite_graph
from data_structures.course_dictionary import CourseDictionary


# ---------- SAMPLE DATASET ----------
# Same shape as the real course data: each course has a "prerequisites" list.
#
#   CS101 --> CS102 --> CS201
#     |                   ^
#     +-----> CS103 ------+
#
# MA101 is on its own, not connected to anything.
def make_sample_courses():
    return {
        "CS101": {"name": "Intro", "capacity": 30, "prerequisites": []},
        "CS102": {"name": "Data Structures", "capacity": 25, "prerequisites": ["CS101"]},
        "CS103": {"name": "Discrete Math", "capacity": 25, "prerequisites": ["CS101"]},
        "CS201": {"name": "Algorithms", "capacity": 20, "prerequisites": ["CS102", "CS103"]},
        "MA101": {"name": "Math", "capacity": 40, "prerequisites": []},
    }


# ---------- build_prerequisite_graph(): normal ----------
def test_graph_for_the_sample_courses():
    graph = build_prerequisite_graph(make_sample_courses())
    # the arrow points from a prerequisite to the course that needs it
    assert graph == {
        "CS101": ["CS102", "CS103"],
        "CS102": ["CS201"],
        "CS103": ["CS201"],
        "CS201": [],
        "MA101": [],
    }


def test_graph_has_every_course_as_a_key():
    graph = build_prerequisite_graph(make_sample_courses())
    assert set(graph.keys()) == {"CS101", "CS102", "CS103", "CS201", "MA101"}


def test_graph_chain():
    courses = {
        "CS101": {"prerequisites": []},
        "CS102": {"prerequisites": ["CS101"]},
        "CS201": {"prerequisites": ["CS102"]},
    }
    assert build_prerequisite_graph(courses) == {
        "CS101": ["CS102"],
        "CS102": ["CS201"],
        "CS201": [],
    }


def test_graph_arrow_points_from_prerequisite_to_dependent():
    courses = {
        "CS101": {"prerequisites": []},
        "CS102": {"prerequisites": ["CS101"]},
    }
    graph = build_prerequisite_graph(courses)
    assert "CS102" in graph["CS101"]       # CS101 -> CS102
    assert "CS101" not in graph["CS102"]   # not the other way around


def test_graph_course_with_two_prerequisites_appears_under_both():
    graph = build_prerequisite_graph(make_sample_courses())
    assert "CS201" in graph["CS102"]
    assert "CS201" in graph["CS103"]


def test_graph_course_with_no_dependents_has_empty_list():
    graph = build_prerequisite_graph(make_sample_courses())
    assert graph["CS201"] == []


def test_graph_unconnected_course_has_empty_list_and_is_in_no_other_list():
    graph = build_prerequisite_graph(make_sample_courses())
    assert graph["MA101"] == []
    for dependents in graph.values():
        assert "MA101" not in dependents


def test_graph_ignores_extra_course_info():
    courses = {
        "CS101": {"name": "Intro", "capacity": 30, "enrolled": {"S1"},
                  "prerequisites": []},
    }
    assert build_prerequisite_graph(courses) == {"CS101": []}


def test_graph_each_course_gets_its_own_list():
    graph = build_prerequisite_graph(make_sample_courses())
    graph["MA101"].append("FAKE")
    assert graph["CS201"] == []   # not shared with MA101


# ---------- build_prerequisite_graph(): edge cases ----------
def test_graph_empty_courses():
    assert build_prerequisite_graph({}) == {}


def test_graph_single_course_without_prerequisites():
    courses = {"CS101": {"prerequisites": []}}
    assert build_prerequisite_graph(courses) == {"CS101": []}


def test_graph_ignores_a_prerequisite_that_is_not_a_course():
    courses = {"CS102": {"prerequisites": ["XXX999"]}}
    graph = build_prerequisite_graph(courses)
    assert graph == {"CS102": []}
    assert "XXX999" not in graph


def test_graph_keeps_real_prerequisites_and_ignores_unknown_ones():
    courses = {
        "CS101": {"prerequisites": []},
        "CS102": {"prerequisites": ["CS101", "XXX999"]},
    }
    assert build_prerequisite_graph(courses) == {"CS101": ["CS102"], "CS102": []}


def test_graph_accepts_prerequisites_as_a_set():
    # CourseDictionary stores prerequisites as a set
    courses = {
        "CS101": {"prerequisites": set()},
        "CS102": {"prerequisites": {"CS101"}},
    }
    assert build_prerequisite_graph(courses) == {"CS101": ["CS102"], "CS102": []}


def test_graph_course_that_lists_itself_as_prerequisite():
    courses = {"A": {"prerequisites": ["A"]}}
    assert build_prerequisite_graph(courses) == {"A": ["A"]}


def test_graph_missing_prerequisites_key_raises_error():
    courses = {"CS101": {"name": "Intro"}}
    with pytest.raises(KeyError):
        build_prerequisite_graph(courses)


def test_graph_does_not_change_the_courses():
    courses = make_sample_courses()
    before = copy.deepcopy(courses)
    build_prerequisite_graph(courses)
    assert courses == before


# ---------- works with the real CourseDictionary ----------
def test_graph_from_a_real_course_dictionary():
    course_dict = CourseDictionary()
    course_dict.add_course("CS101", "Intro", 30)
    course_dict.add_course("CS102", "Data Structures", 25, ["CS101"])
    course_dict.add_course("CS201", "Algorithms", 20, ["CS102"])

    graph = build_prerequisite_graph(course_dict.get_all_courses())
    assert graph == {
        "CS101": ["CS102"],
        "CS102": ["CS201"],
        "CS201": [],
    }
