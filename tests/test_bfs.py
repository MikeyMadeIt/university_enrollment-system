from algorithms.bfs import bfs, bfs_levels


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


# ---------- bfs(): normal ----------
def test_bfs_visits_level_by_level():
    graph = make_sample_graph()
    assert bfs(graph, "CS101") == ["CS101", "CS102", "CS103", "CS201"]


def test_bfs_starts_with_the_start_course():
    graph = make_sample_graph()
    assert bfs(graph, "CS102")[0] == "CS102"


def test_bfs_from_the_middle_of_the_graph():
    graph = make_sample_graph()
    assert bfs(graph, "CS102") == ["CS102", "CS201"]


def test_bfs_does_not_visit_a_course_twice():
    graph = make_sample_graph()
    result = bfs(graph, "CS101")
    assert result.count("CS201") == 1   # reachable through CS102 and CS103
    assert len(result) == len(set(result))


def test_bfs_does_not_reach_unconnected_courses():
    graph = make_sample_graph()
    assert "MA101" not in bfs(graph, "CS101")


def test_bfs_goes_wide_before_deep():
    # BFS must give A, B, C, D (DFS would give A, B, D, C)
    graph = {"A": ["B", "C"], "B": ["D"], "C": [], "D": []}
    assert bfs(graph, "A") == ["A", "B", "C", "D"]


def test_bfs_follows_the_neighbor_order_in_the_graph():
    graph = {"A": ["C", "B"], "B": [], "C": []}
    assert bfs(graph, "A") == ["A", "C", "B"]


# ---------- bfs(): edge cases ----------
def test_bfs_course_with_no_neighbors():
    graph = make_sample_graph()
    assert bfs(graph, "CS201") == ["CS201"]


def test_bfs_start_not_in_graph_returns_only_the_start():
    graph = make_sample_graph()
    assert bfs(graph, "XXX999") == ["XXX999"]


def test_bfs_empty_graph():
    assert bfs({}, "CS101") == ["CS101"]


def test_bfs_handles_a_cycle_without_looping_forever():
    graph = {"A": ["B"], "B": ["A"]}
    assert bfs(graph, "A") == ["A", "B"]


def test_bfs_handles_a_course_pointing_to_itself():
    graph = {"A": ["A"]}
    assert bfs(graph, "A") == ["A"]


def test_bfs_long_chain():
    graph = {"A": ["B"], "B": ["C"], "C": ["D"], "D": []}
    assert bfs(graph, "A") == ["A", "B", "C", "D"]


def test_bfs_does_not_change_the_graph():
    graph = make_sample_graph()
    bfs(graph, "CS101")
    assert graph == make_sample_graph()


# ---------- bfs_levels(): normal ----------
def test_bfs_levels_from_the_first_course():
    graph = make_sample_graph()
    assert bfs_levels(graph, "CS101") == {
        "CS101": 0, "CS102": 1, "CS103": 1, "CS201": 2,
    }


def test_bfs_levels_start_course_is_level_zero():
    graph = make_sample_graph()
    assert bfs_levels(graph, "CS102")["CS102"] == 0


def test_bfs_levels_from_the_middle_of_the_graph():
    graph = make_sample_graph()
    assert bfs_levels(graph, "CS102") == {"CS102": 0, "CS201": 1}


def test_bfs_levels_uses_the_shortest_distance():
    # C can be reached directly (level 1) or through B (level 2); level 1 wins
    graph = {"A": ["B", "C"], "B": ["C"], "C": []}
    assert bfs_levels(graph, "A")["C"] == 1


def test_bfs_levels_does_not_include_unconnected_courses():
    graph = make_sample_graph()
    assert "MA101" not in bfs_levels(graph, "CS101")


def test_bfs_levels_long_chain():
    graph = {"A": ["B"], "B": ["C"], "C": ["D"], "D": []}
    assert bfs_levels(graph, "A") == {"A": 0, "B": 1, "C": 2, "D": 3}


# ---------- bfs_levels(): edge cases ----------
def test_bfs_levels_course_with_no_neighbors():
    graph = make_sample_graph()
    assert bfs_levels(graph, "CS201") == {"CS201": 0}


def test_bfs_levels_start_not_in_graph():
    graph = make_sample_graph()
    assert bfs_levels(graph, "XXX999") == {"XXX999": 0}


def test_bfs_levels_empty_graph():
    assert bfs_levels({}, "CS101") == {"CS101": 0}


def test_bfs_levels_handles_a_cycle_without_looping_forever():
    graph = {"A": ["B"], "B": ["A"]}
    assert bfs_levels(graph, "A") == {"A": 0, "B": 1}


def test_bfs_levels_handles_a_course_pointing_to_itself():
    graph = {"A": ["A"]}
    assert bfs_levels(graph, "A") == {"A": 0}


def test_bfs_levels_does_not_change_the_graph():
    graph = make_sample_graph()
    bfs_levels(graph, "CS101")
    assert graph == make_sample_graph()


# ---------- both functions together ----------
def test_bfs_and_bfs_levels_reach_the_same_courses():
    graph = make_sample_graph()
    assert set(bfs(graph, "CS101")) == set(bfs_levels(graph, "CS101"))


def test_bfs_order_matches_bfs_levels_order():
    graph = make_sample_graph()
    assert bfs(graph, "CS101") == list(bfs_levels(graph, "CS101"))
