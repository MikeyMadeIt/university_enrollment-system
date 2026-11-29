import copy

from algorithms.prerequisite_graph import build_prerequisite_graph
from algorithms.topological_sort import topological_sort


# ---------- SAMPLE DATASET ----------
# The graph points from a prerequisite to the courses that need it:
#
#   CS101 --> CS102 --> CS201
#     |                   ^
#     +-----> CS103 ------+
#
# MA101 is on its own, not connected to anything.
def make_sample_graph():
    return {
        "CS101": ["CS102", "CS103"],
        "CS102": ["CS201"],
        "CS103": ["CS201"],
        "CS201": [],
        "MA101": [],
    }


def assert_prerequisites_come_first(graph, order):
    """Every course must appear BEFORE the courses that need it."""
    for course, dependents in graph.items():
        for dependent in dependents:
            assert order.index(course) < order.index(dependent), (
                f"{course} should come before {dependent}"
            )


# ---------- topological_sort(): normal ----------
def test_sort_chain_gives_the_only_valid_order():
    graph = {"A": ["B"], "B": ["C"], "C": []}
    assert topological_sort(graph) == ["A", "B", "C"]


def test_sort_chain_written_in_reverse_order_still_works():
    graph = {"C": [], "B": ["C"], "A": ["B"]}
    assert topological_sort(graph) == ["A", "B", "C"]


def test_sort_longer_chain_in_scrambled_order():
    graph = {"D": ["E"], "B": ["C"], "A": ["B"], "C": ["D"], "E": []}
    assert topological_sort(graph) == ["A", "B", "C", "D", "E"]


def test_sort_sample_graph_puts_prerequisites_first():
    graph = make_sample_graph()
    order = topological_sort(graph)
    assert_prerequisites_come_first(graph, order)


def test_sort_sample_graph_cs101_is_before_cs201():
    order = topological_sort(make_sample_graph())
    assert order.index("CS101") < order.index("CS201")


def test_sort_course_needed_by_two_courses_comes_before_both():
    order = topological_sort(make_sample_graph())
    assert order.index("CS101") < order.index("CS102")
    assert order.index("CS101") < order.index("CS103")


def test_sort_course_that_needs_two_courses_comes_after_both():
    order = topological_sort(make_sample_graph())
    assert order.index("CS102") < order.index("CS201")
    assert order.index("CS103") < order.index("CS201")


def test_sort_includes_every_course_once():
    order = topological_sort(make_sample_graph())
    assert sorted(order) == ["CS101", "CS102", "CS103", "CS201", "MA101"]
    assert len(order) == len(set(order))


def test_sort_includes_unconnected_courses():
    order = topological_sort(make_sample_graph())
    assert "MA101" in order


def test_sort_two_starting_courses_that_share_a_dependent():
    graph = {"A": ["C"], "B": ["C"], "C": []}
    order = topological_sort(graph)
    assert_prerequisites_come_first(graph, order)
    assert sorted(order) == ["A", "B", "C"]


def test_sort_returns_a_list():
    assert isinstance(topological_sort(make_sample_graph()), list)


# ---------- topological_sort(): edge cases ----------
def test_sort_empty_graph():
    assert topological_sort({}) == []


def test_sort_single_course():
    assert topological_sort({"A": []}) == ["A"]


def test_sort_courses_with_no_connections():
    order = topological_sort({"A": [], "B": [], "C": []})
    assert sorted(order) == ["A", "B", "C"]
    assert len(order) == 3


def test_sort_includes_a_course_that_is_only_listed_as_a_dependent():
    # "B" is not a key in the graph, but A points to it
    order = topological_sort({"A": ["B"]})
    assert order == ["A", "B"]


def test_sort_course_pointing_to_itself():
    assert topological_sort({"A": ["A"]}) == ["A"]


def test_sort_cycle_does_not_loop_forever():
    # A needs B and B needs A. The code does not report an error;
    # it just returns every course once.
    order = topological_sort({"A": ["B"], "B": ["A"]})
    assert sorted(order) == ["A", "B"]
    assert len(order) == 2


def test_sort_does_not_change_the_graph():
    graph = make_sample_graph()
    before = copy.deepcopy(graph)
    topological_sort(graph)
    assert graph == before


def test_sort_gives_the_same_result_when_run_twice():
    graph = make_sample_graph()
    assert topological_sort(graph) == topological_sort(graph)


# ---------- works with build_prerequisite_graph ----------
def test_sort_with_a_graph_built_from_courses():
    courses = {
        "CS101": {"prerequisites": []},
        "CS102": {"prerequisites": ["CS101"]},
        "CS201": {"prerequisites": ["CS102"]},
    }
    graph = build_prerequisite_graph(courses)
    assert topological_sort(graph) == ["CS101", "CS102", "CS201"]


def test_sort_with_a_built_graph_that_has_two_prerequisites():
    courses = {
        "CS101": {"prerequisites": []},
        "CS102": {"prerequisites": ["CS101"]},
        "CS103": {"prerequisites": ["CS101"]},
        "CS201": {"prerequisites": ["CS102", "CS103"]},
    }
    graph = build_prerequisite_graph(courses)
    order = topological_sort(graph)
    assert_prerequisites_come_first(graph, order)
    assert order[0] == "CS101"
    assert order[-1] == "CS201"
