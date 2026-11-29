# This file arranges courses in a valid order - lahat ng prerequisite.

def topological_sort(graph):
    state = {}  # 0/unseen, 1/on recursion path, 2/complete
    result = []

    def visit(course):
        if state.get(course) == 1:
            raise ValueError("Prerequisite cycle detected")
        if state.get(course) == 2:
            return
        state[course] = 1
        
        for neighbor in graph.get(course, []):
            visit(neighbor)
        state[course] = 2
        result.append(course)

    for course in graph:
        visit(course)

    result.reverse()
    return result
