from algorithms.dfs import dfs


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


# ---------- dfs(): normal ----------
def test_dfs_from_the_first_course():
    graph = make_sample_graph()
    # Your dfs uses a stack, so it takes the LAST neighbor first (CS103),
    # goes all the way down to CS201, and only then comes back to CS102.
    assert dfs(graph, "CS101") == ["CS101", "CS103", "CS201", "CS102"]


def test_dfs_starts_with_the_start_course():
    graph = make_sample_graph()
    assert dfs(graph, "CS102")[0] == "CS102"


def test_dfs_from_the_middle_of_the_graph():
    graph = make_sample_graph()
    assert dfs(graph, "CS102") == ["CS102", "CS201"]


def test_dfs_visits_every_reachable_course():
    graph = make_sample_graph()
    assert set(dfs(graph, "CS101")) == {"CS101", "CS102", "CS103", "CS201"}


def test_dfs_does_not_visit_a_course_twice():
    graph = make_sample_graph()
    result = dfs(graph, "CS101")
    assert result.count("CS201") == 1   # reachable through CS102 and CS103
    assert len(result) == len(set(result))


def test_dfs_does_not_reach_unconnected_courses():
    graph = make_sample_graph()
    assert "MA101" not in dfs(graph, "CS101")


def test_dfs_goes_deep_before_wide():
    # After C, DFS must go down to D right away, before coming back to B.
    # (BFS would give A, B, C, D.)
    graph = {"A": ["B", "C"], "B": [], "C": ["D"], "D": []}
    result = dfs(graph, "A")
    assert result == ["A", "C", "D", "B"]
    assert result.index("D") == result.index("C") + 1


def test_dfs_takes_the_last_neighbor_first():
    graph = {"A": ["B", "C"], "B": [], "C": []}
    assert dfs(graph, "A") == ["A", "C", "B"]


def test_dfs_long_chain():
    graph = {"A": ["B"], "B": ["C"], "C": ["D"], "D": []}
    assert dfs(graph, "A") == ["A", "B", "C", "D"]


# ---------- dfs(): edge cases ----------
def test_dfs_course_with_no_neighbors():
    graph = make_sample_graph()
    assert dfs(graph, "CS201") == ["CS201"]


def test_dfs_start_not_in_graph_returns_only_the_start():
    graph = make_sample_graph()
    assert dfs(graph, "XXX999") == ["XXX999"]


def test_dfs_empty_graph():
    assert dfs({}, "CS101") == ["CS101"]


def test_dfs_handles_a_cycle_without_looping_forever():
    graph = {"A": ["B"], "B": ["A"]}
    assert dfs(graph, "A") == ["A", "B"]


def test_dfs_handles_a_course_pointing_to_itself():
    graph = {"A": ["A"]}
    assert dfs(graph, "A") == ["A"]


def test_dfs_course_waiting_twice_on_the_stack_is_visited_once():
    # C gets put on the stack twice (from A and from B), but must show up once
    graph = {"A": ["C", "B"], "B": ["C"], "C": []}
    result = dfs(graph, "A")
    assert result == ["A", "B", "C"]
    assert result.count("C") == 1


def test_dfs_does_not_change_the_graph():
    graph = make_sample_graph()
    dfs(graph, "CS101")
    assert graph == make_sample_graph()
