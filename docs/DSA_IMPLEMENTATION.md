# Data Structures and Algorithms Implementation

The named structures and algorithms below are executable code used by service
workflows or Reports. Graph edges point from a prerequisite to its dependent
course; traversals from a course therefore show downstream dependent courses.

| Structure / algorithm | Implementation and key functions | Called in system; input → output; purpose |
|---|---|---|
| StudentDictionary | `data_structures/student_dictionary.py`: `add_student`, `get_student`, `student_exist`, `add_completed_course`, `has_completed`, `delete_student`, `get_all_student`, `update_student`. | `StudentService` uses an ID-keyed dictionary for records and completed-course sets. Student ID → record/boolean; update preserves completed courses. |
| CourseDictionary | `data_structures/course_dictionary.py`: `add_course`, `get_course`, `course_exists`, `has_slot`, `enroll_student`, `drop_student`, `meets_prerequisites`, `get_all_courses`. | `CourseService` and `EnrollmentService` use a code-keyed dictionary. Course code → course record, roster, prerequisites, or capacity decision. |
| EnrollmentSet | `data_structures/enrollment_set.py`: `is_duplicate`, `add_enrollment`, `remove_enrollment`, `get_courses_of_student`, `get_students_of_course`. | `EnrollmentService` uses `(student_id, course_code)` pairs to reject duplicates and update active pairs. Pair → membership/update result; scans produce related course/student sets. |
| EnrollmentList | `data_structures/enrollment_list.py`: `add_record`, `get_all_records`, `filter_by_student`, `filter_by_course`. | `EnrollmentService` stores active enrollment rows/timestamps; Records and Reports read/filter them. Enrollment input → ordered record; student/course ID → matching list. It is an active record collection, not a historical drop log. |
| Linear searching | `algorithms/searching.py`: `linear_search_by_id`, `linear_search_by_name`, `linear_search_all_by_name`, `linear_search_students`, `search_courses_by_keyword`. | `StudentService.search_all` scans IDs exactly first, then performs case-insensitive partial matching on names; `CourseService.search` scans codes and names. Query → zero or more records. |
| Bubble sorting | `algorithms/sorting.py`: `bubble_sort_by_name`, `bubble_sort_courses_by_capacity`. | `ReportService.enrollment_report` orders report rows by the selected value using the name-key bubble sort; `course_capacity_report` orders course rows by capacity using the course sort. Input list → sorted copy. |
| Prerequisite graph | `algorithms/prerequisite_graph.py`: `build_prerequisite_graph`. | `CourseService.prerequisite_graph` maps catalog prerequisite references to adjacency lists, with prerequisite → dependent edges. Catalog dictionary → directed graph. |
| DFS | `algorithms/dfs.py`: `dfs`. | `EnrollmentService` explores dependents during prerequisite validation and exposes traversal to Reports. Graph/start course → depth-first course list. |
| BFS | `algorithms/bfs.py`: `bfs`, `bfs_levels`. | `EnrollmentService` and Reports show downstream traversal and dependency distance. Graph/start course → breadth-first list or course-to-level map. `deque` provides efficient queue removal. |
| Topological sorting | `algorithms/topological_sort.py`: `topological_sort`. | `CourseService` validates edits and `EnrollmentService`/Reports show a valid catalog sequence. Graph → prerequisite-before-dependent order; a cycle raises `ValueError`. |

## Why these structures fit

Student and course IDs are natural dictionary keys. Enrollment uniqueness is a
pair membership problem, so a set avoids repeated scans for duplicate pairs.
The enrollment list retains display/report ordering and timestamps. A directed
graph represents prerequisite dependencies; DFS/BFS answer traversal questions
and topological sorting checks whether a valid sequence exists.

## Complexity convention

Let `S` be students, `C` courses, `E` active enrollment pairs, `V` graph nodes,
`P` prerequisite links, and `n` report rows. Python dictionary/set operations
are average-case O(1), worst-case O(n) under hash collisions. See
[COMPLEXITY_ANALYSIS.md](COMPLEXITY_ANALYSIS.md) for details and limitations.

## Limitations of the implementation

`EnrollmentSet.get_courses_of_student` and `get_students_of_course` scan all
active pairs. DFS/BFS currently use a list for visited membership, so their
actual worst-case cost is higher than textbook implementations with a visited
set. The required bubble sorts are intentionally quadratic. The enrollment
prerequisite check runs DFS from each candidate node to find transitive
requirements; this is correct for the current small catalog but can be
optimized if catalog size grows.
