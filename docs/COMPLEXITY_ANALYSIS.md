# Complexity Analysis

Complexities describe the current code, not ideal textbook replacements. Hash
operations assume normal Python dictionary/set behavior unless noted. `L` is
the compared string length; `K` is the number of returned matches.

| Operation | Best | Average | Worst | Extra space |
|---|---:|---:|---:|---:|
| Student/course dictionary get, add, update, membership | O(1) | O(1) | O(n) | O(1) per operation (O(n) total stored records) |
| EnrollmentSet duplicate/add/remove pair | O(1) | O(1) | O(E) | O(1) per operation; O(E) total pairs |
| EnrollmentSet filter by student/course | O(E) | O(E) | O(E) | O(E) result set worst case |
| EnrollmentList append record | O(1) amortized | O(1) amortized | O(n) resize | O(1) amortized; O(E) total |
| EnrollmentList filter | O(E) | O(E) | O(E) | O(E) result list worst case |
| Linear student ID/name search | O(1) if first record matches | O(S·L) | O(S·L) | O(K) result list; O(1) scan state |
| Course keyword search | O(C·L) | O(C·L) | O(C·L) | O(K) |
| `bubble_sort_by_name` | O(n²) | O(n²) | O(n²) | O(n) copied list |
| `bubble_sort_courses_by_capacity` | O(n²) | O(n²) | O(n²) | O(n) copied list |
| Build prerequisite graph | O(V + P) | O(V + P) | O(V + P) | O(V + P) adjacency representation |
| DFS | O(V + P) on a chain-like graph with favorable visited membership; up to O(V² + P) due to list membership | O(V² + P) | O(V² + P) | O(V) stack and visited list |
| BFS traversal | O(V + P) for favorable membership; up to O(V² + P) due to list membership | O(V² + P) | O(V² + P) | O(V) queue and visited list |
| BFS dependency levels | O(V + P) average | O(V + P) | O(V + P) | O(V) level map and queue |
| Topological sort | O(V + P) average | O(V + P) | O(V + P) | O(V) state/result/recursion stack |
| Data integrity scan | O(S + C + E·(V² + P) + P) | O(S + C + E·(V² + P) + P) | Same, plus pathological hash-container behavior | O(S + C + E + P) diagnostic indexes |

### Notes

- The existing bubble sorts do not stop early after an already sorted pass, so
  their best case is still quadratic.
- DFS/BFS retain the existing list-based visited behavior; checking membership
  in that list costs O(V). BFS uses `collections.deque` for queue removal.
- Python's built-in hash containers have worst-case collision behavior that can
  be linear, hence worst-case lookup claims differ from average case.
- Enrollment prerequisite validation scans the graph with DFS from candidate
  nodes to find transitive requirements. Its cost is approximately
  O(V·(V² + P)) with the current DFS membership behavior.
- Storage load/save cost is O(B) in JSON bytes plus filesystem operations; a
  valid existing file is copied once to `.bak` before replacement.
