# 05 — Records

## A. Page Overview

Records is a review page for enrollment rows already held by the enrollment
service. It presents the record table and provides a lookup by student ID,
first name, or last name.
It does not create or remove registrations. Enrollments is the transaction
page; Records is for inspection after or between transactions.

## B. Page Layout and Components

- **Title and subtitle:** identify the enrollment record review function.
- **Current Active Enrollment Records table:** columns are Student ID / Name,
  Course Code / Name, and Date and Time. It has vertical and horizontal
  scrollbars and a no-records message.
- **Student Enrollment Search panel:** one ID-or-name entry and Search Student
  button; Enter also starts the search.
- **Search result and student name labels:** report success/failure and show
  the resolved name.
- **Scrollable student course-results area:** lists each matching student's
  active course code/name, status, and timestamp, or says there are no active
  records for the student.
- There is no separate refresh, filter dropdown, edit, add, or delete control.

## C. Detailed Feature and Function Explanations

All page controls are intended for the university registrar or authorized
administrative staff; this page is a review interface, not student access.

### Current Active Enrollment Records table

**Purpose and user:** Registrar staff can review registrations across the
system, including identifiers, readable names, and timestamps.

**How it works:** `RecordsPage.load_enrollment_records()` gets rows from
`EnrollmentService.all()`. For each row, it resolves `student_id` with
`StudentService.get()` and `course_code` with `CourseService.get()`. The table
displays `ID - Name`, `Code - Course Name`, and the row timestamp.

**Output:** Rows are loaded when `RecordsPage` is constructed. In
`MainWindow.show_page()`, changing pages destroys and constructs the selected
page, so returning to Records reloads the rows. There is no explicit refresh
button.

**Missing references:** When a referenced student or course cannot be resolved,
the table displays an explicit marker such as `Missing student record (ID)` or
`Missing course record (CODE)`. It does not invent a name. These rows should be
investigated with Reports → Check Data Integrity.

**Data nuance:** The section heading says “Current Active Enrollment Records,”
but `EnrollmentService.all()` returns its transaction record list. At startup,
well-formed orphan rows, duplicate source rows, and rows excluded from active
indexes because of capacity are retained in that list for review/diagnostics.
The Dashboard's active count instead comes from the unique valid
`EnrollmentSet`. Therefore a problematic persisted row can appear in this
table without contributing to the active count. Reports' integrity check can
identify such discrepancies.

**Example Scenario:** The registrar sees `25-0543 - Ricamata, Michael` paired
with `CS101 - Introduction to Computing` and its saved timestamp.

### Student Enrollment Search

**What is it?** A focused lookup of active enrollment rows for students
matching an ID or name query.

**Input:** Exact or partial Student ID, first name, or last name. Clicking
Search Student or pressing Enter calls `RecordsPage.search_student()`.

**How it works:** Blank input displays a validation message. The page calls
`StudentService.search_all()`, which uses the same self-implemented linear
search as Students. Each match is displayed with its readable ID and name.
For each student, `EnrollmentService.for_student()` returns their saved rows;
the page retains only pairs in the active `EnrollmentSet`. Course codes are
resolved with `CourseService.get()`. The output includes Active status and the
saved timestamp. Students with no valid active rows receive a clear message.

**Output:** A match count, matching student names, and a vertically scrollable
list of active course code/name, status, and timestamp. A no-match query
displays “No students match this search.”

**Behind the scenes:** `StudentService.search_all()` passes the query to
`linear_search_students()` in `algorithms/searching.py`. For each student,
`EnrollmentService.for_student()` filters `EnrollmentList` with
`filter_by_student()`; `EnrollmentSet.is_duplicate()` confirms the pair is
active. The course lookup uses `CourseDictionary` through `CourseService.get()`.

**Example Scenario:** Searching `0543` can find ID `25-0543`; searching
`Michael` or `Ricamata` can find the same student and display their active
course rows. A non-matching search displays a no-results message.

### Difference from Enrollments

Enrollments accepts a student and a course and runs validation to create a new
transaction. Records accepts no transaction data; it reads existing rows and
resolves them for display. A course drop is performed from the Courses page's
roster dialog, not in Records.

## D. Data Structures and Algorithms

- **EnrollmentList — `data_structures/enrollment_list.py`:** Its transaction
  dictionaries provide the table rows. `filter_by_student(student_id)` accepts
  an ID and returns a list of matching rows by scanning the list; it is O(r)
  time for r rows and O(k) result space for k matches. This structure keeps
  timestamps and the row history required for review.
- **EnrollmentSet — `data_structures/enrollment_set.py`:** Stores unique active
  pairs. Records does not use it for its table, but the Dashboard and enrollment
  service use it for active counts and duplicate checks. Keeping the set
  separate lets the system distinguish the valid active index from source rows
  retained for diagnostics.
- **StudentDictionary and CourseDictionary:** `StudentService.get()` and
  `CourseService.get()` resolve row IDs and course codes to names for display.
  These dictionaries use ID/code keys and provide average O(1) lookup.
- No sorting, DFS, BFS, or topological sort is called by this page.

## Typical User Workflow

1. Open Records after enrollment activity.
2. Review the table's student, course, and timestamp columns.
3. Enter a student ID or part of a first/last name under Student Enrollment Search.
4. Click Search Student.
5. Review matching student names and active course rows, or read the no-records
   or missing-reference message.
6. If a missing reference or unexpected row appears, open Reports and run the
   data integrity check.

## How to Explain This Page During the Presentation

“Records is for reviewing registrations that have already been processed. The
main table resolves student IDs and course codes into names and shows the
timestamp. The student search accepts exact/partial IDs and partial names.
Unlike Enrollments,
this page does not submit transactions; it helps the registrar inspect the
results.”

## Possible Questions and Answers

**Q: Why have both Enrollments and Records?**

A: Enrollments performs a validated transaction. Records reviews stored
enrollment rows after that transaction.

**Q: What happens if the ID points to a missing student?**

A: The table shows a `Missing student record` marker and does not invent a
name. Reports can diagnose the orphan.

**Q: Does Records search by student name and partial ID?**

A: Yes. It reuses `StudentService.search_all()`, so it accepts first/last name
matches and exact or partial IDs, like the Students page.

**Q: Is every row in the table necessarily counted as active?**

A: Not in inconsistent data. The record list can retain orphan, duplicate, or
capacity-excluded source rows; the unique valid active set drives active counts.

**Q: Is there a refresh button?**

A: No. The page reloads from services when opened or when navigated to again.
