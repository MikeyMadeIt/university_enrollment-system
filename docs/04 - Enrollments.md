# 04 — Enrollments

## A. Page Overview

The Enrollments page is the registrar's transaction screen. It takes a student
ID and one course selection, then asks the enrollment service to validate the
request before recording it. It is distinct from Records, which is for reviewing
existing enrollment rows.

## B. Page Layout and Components

- **Title and description:** explain that this is an enrollment transaction and
  that prerequisite and capacity checks occur at submission.
- **Student Information panel:** Student ID entry, Check Student button, status
  text, and the resolved student name.
- **Select Course panel:** a scrollable list of radio options. Each option shows
  course code, name, enrolled/capacity count, available slots, and prerequisite
  codes. Courses with no available slots are disabled.
- **Submit Enrollment button:** submits the entered ID and selected course.
- **Result message:** displays success, missing input, or the service's
  rejection reason.
- There is no enrollment-record table or Drop Enrollment button on this page.
  Dropping is available from the course roster dialog on Courses.

## C. Detailed Feature and Function Explanations

All page controls are intended for the university registrar or authorized
administrative staff; students do not submit their own registrations.

### Student ID and Check Student

**Purpose:** Let the registrar confirm which student ID is being used before
submitting an enrollment.

**Input:** Student ID text.

**How it works:** `EnrollmentsPage.check_student()` checks for blank input, then
calls `StudentService.get()`. It displays a message and the student's full name
when found, or an error when the ID is missing/unknown.

**Important behavior:** Check Student is a convenience lookup, not a required
authorization step. Submit Enrollment independently rechecks the ID in
`EnrollmentService.enroll()`, so skipping the Check Student button does not
bypass validation.

**Example Scenario:** Entering `25-0543` and clicking Check Student displays
the student's stored name before the registrar chooses a course.

### Course choices

**What is it?** A radio-button list containing one option per catalog course.

**Displayed input context:** Each line shows code/name, current valid active
enrollment count over capacity, computed slots remaining, and prerequisite
codes (or `None`). Selecting a radio option sets `selected_course` to its code.

**Capacity behavior:** The page recalculates `available = capacity -
count_for_course` while rendering. A course with zero or fewer available slots
is disabled in the UI. The service still checks capacity at submission because
the data may have changed or the UI may be stale.

**Refresh:** `render_course_choices()` reloads the catalog and is called after a
successful enrollment so counts and disabled options are updated. It also runs
when the page is created.

**Example Scenario:** A course with capacity 40 and 39 active students displays
one available slot; after a successful enrollment, rerendering shows the course
full and disables its radio option.

### Submit Enrollment

**What is it?** The primary action that creates one active student-course pair.

**Input:** Nonempty Student ID and selected course code.

**How it works, in order:**

1. The page checks that both fields are present; otherwise it displays an
   inline message.
2. `EnrollmentService.enroll()` normalizes ID and course code to uppercase.
3. It verifies the student and course exist.
4. It rejects an existing active pair and rejects a course the student has
   already completed.
5. It checks the prerequisite graph for cycles and determines prerequisite
   ancestors. Required courses must appear in the student's `completed_courses`
   set; being currently enrolled in a prerequisite does not count as completion.
6. It checks remaining capacity using both the enrollment set and the course
   dictionary's slot check.
7. It inserts the pair into `EnrollmentSet`, adds the student to the course's
   enrolled set, and appends a timestamped row to `EnrollmentList`.
8. It persists `enrollments.json` and the derived course roster cache in
   `courses.json`. If persistence fails, it rolls back the in-memory additions.
9. On success, the page displays confirmation and rerenders course choices.

**Timestamp:** New rows use local machine time with timezone offset in ISO
format, to seconds.

### Rejection cases

| Condition | Verified behavior |
|---|---|
| Student ID blank or no course selected | Page displays “Please enter a Student ID and select a course.” |
| Student does not exist | Service raises a not-found `ValueError`; page displays “Enrollment failed” and the reason. |
| Course does not exist | Service raises a not-found `ValueError`; page displays the reason. |
| Already actively enrolled | Service rejects the duplicate pair. |
| Already completed this course | Service rejects another enrollment in that course. |
| Required course not completed | Service rejects with the missing prerequisite codes. |
| Course full | UI disables a full course; the service independently raises “Course is full” if submitted. |
| Prerequisite cycle | Topological validation raises a cycle error, which is displayed as a failure. |

The page does not show a separate confirmation dialog before an enrollment;
clicking Submit attempts the transaction immediately.

**One course per submission:** The interface uses a radio-button selection and
`EnrollmentService.enroll(student_id, course_code)` processes one pair per
call. This keeps each validation and persistence rollback tied to one student-
course transaction. There is no batch-enrollment operation.

**CS101 / CS102 rule:** `CS102` lists `CS101` as a prerequisite. If the student
is merely active in CS101 but `CS101` is absent from `completed_courses`, the
service rejects CS102 with the missing prerequisite code. After the registrar
verifies completion and records it through the Students page, the prerequisite
check can pass. The enrollment service does not enforce year-level or program
eligibility; no such policy is defined in this implementation.

**Example Scenario:** The registrar enters a valid student ID, selects an
available course whose prerequisites are recorded as completed, then clicks
Submit Enrollment. The service records the pair and a timestamp and the page
shows success.

### Dropping an enrollment

There is no drop control on this page. The actual UI path is Courses →
double-click a course → select the student in the roster → Drop Student →
confirm. That path calls `EnrollmentService.drop()` and updates the active set,
record list, roster, and persisted files. This placement is worth remembering
when demonstrating enrollment removal.

## D. Data Structures and Algorithms

- **EnrollmentSet — `data_structures/enrollment_set.py`:** Stores pairs of
  `(student_id, course_code)` for active registrations. `is_duplicate()`,
  `add_enrollment()`, and `remove_enrollment()` check and update uniqueness;
  `get_courses_of_student()` and `get_students_of_course()` produce filtered
  sets. Input is an ID/code pair; output is membership, success, or a related
  set. Pair membership/add/remove are average O(1); the filtering methods scan
  all p active pairs (O(p)). Example: a second `(25-0543, CS101)` insertion is
  rejected.
- **EnrollmentList — `data_structures/enrollment_list.py`:** Keeps transaction
  dictionaries with student ID, course code, and timestamp in insertion order.
  `add_record()`, `filter_by_student()`, and `filter_by_course()` accept a new
  row or filter key and return a row/list. Filtering is O(r) for r rows. It is
  useful for Records and reports because it preserves displayable transaction
  information rather than only membership.
- **CourseDictionary and StudentDictionary:** The former stores capacity,
  prerequisites, and enrolled IDs and provides `has_slot()`,
  `enroll_student()`, and `meets_prerequisites()`. The latter retrieves student
  information and completed-course sets. These keyed dictionaries connect the
  selected IDs to the rules applied before an enrollment is accepted.
- **Prerequisite graph — `algorithms/prerequisite_graph.py`:** Input is the
  CourseDictionary mapping; output is an adjacency list with prerequisite to
  dependent edges. `EnrollmentService.enroll()` uses graph traversal to
  identify every prerequisite ancestor of the selected course.
- **DFS — `algorithms/dfs.py`:** `dfs(graph, start_course)` uses an explicit
  stack and returns the start node plus reachable dependents. Enrollment
  validation uses this output in reverse membership reasoning: a node that can
  reach the target is one of its prerequisite ancestors. The implementation
  uses a visited list, so membership checks are linear; worst-case time can be
  O(V²+E) for V nodes and E edges.
- **Topological sort — `algorithms/topological_sort.py`:** The service calls
  `topological_sort()` before committing enrollment. It returns a valid full
  course ordering or raises on a cycle. This prevents a transaction from
  proceeding against a cyclic prerequisite catalog. Traversal is O(V+E) time
  with O(V) state and recursion space.
- **Persistence:** `JsonStorage` reads/writes `data/enrollments.json` and
  `data/courses.json`. The active pair set is rebuilt from eligible rows at
  startup; the transaction list also retains certain source rows for diagnosis.

## Typical User Workflow

1. Open Enrollments.
2. Enter the student's ID and optionally click Check Student to verify the
   resolved name.
3. Review the course choices, available seats, and prerequisite codes.
4. Select one course with an available slot.
5. Click Submit Enrollment.
6. Read the result message. If rejected for a missing prerequisite, verify the
   student's completed-course record in Students before trying again.
7. After success, confirm the refreshed course count and review the row in
   Records.

## How to Explain This Page During the Presentation

“The Enrollments page processes one registration at a time. It shows the
student and the available courses, including seat counts and prerequisite
codes. When the registrar submits, the service checks the student, course,
duplicates, completed prerequisites, and capacity. Only after all checks pass
does it update the active enrollment set, transaction list, and course roster
data.”

## Possible Questions and Answers

**Q: Does the registrar have to click Check Student before submitting?**

A: No. It is a lookup aid. The enrollment service always checks the student
again when Submit Enrollment is clicked.

**Q: Does enrolling in the prerequisite satisfy it?**

A: No. The implementation checks completed courses, which are recorded
separately from active enrollment.

**Q: How is duplicate enrollment prevented?**

A: The service checks and inserts the student-course pair in `EnrollmentSet`.

**Q: What happens if the course is full?**

A: The page disables the option when it renders as full, and the service also
checks capacity during submission.

**Q: Where does the drop action live?**

A: In the selected course's enrolled-student roster dialog on the Courses page.
