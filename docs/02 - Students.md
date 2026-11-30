# 02 — Students

## A. Page Overview

The Students page is the registrar's workspace for official student records.
It supports searching, registering, reviewing, editing, and deleting students.
Student records are needed by the enrollment workflow so the system can verify
that a selected ID exists and show the correct student name.

The application is an administrative desktop tool. Students are the subjects
of these records; they do not sign in or use a student portal here.

## B. Page Layout and Components

- **Title and description:** identify the page and explain that search supports
  IDs and partial first/last names.
- **Search entry:** accepts an ID or name query; Enter also submits search.
- **Search button:** runs the same search callback.
- **Show All button:** clears the query and restores all records.
- **Search result message:** reports validation, match count, or no result.
- **Student Records table:** shows Student ID, Student Name, Academic Program,
  Year Level, and Classification. It has vertical and horizontal scrollbars and
  an empty-state message.
- **Edit Student, Delete Student, and + Add Student buttons:** act on the
  selected row or open a new registration form.
- **Double-click a table row:** opens Student Information.
- **Registration dialog actions:** Register Student or Save Changes submits the
  form; Cancel closes it without invoking the service callback.
- **Student Information actions:** + Add Completed Course opens a course
  dropdown; Close closes the details window. The child dialog has Add Course
  and Cancel actions.

## C. Detailed Feature and Function Explanations

All page controls are intended for the university registrar or authorized
administrative staff; students do not use this page directly.

### Student search

**What is it?** One search box for student ID or name.

**Purpose and user:** It helps registrar staff locate records without browsing
the whole table.

**How it works:** Clicking Search or pressing Enter calls
`StudentsPage.search_student()`. Empty text produces an instruction and leaves
the complete list displayed. Otherwise `StudentService.search_all()` passes the
query to the self-implemented `linear_search_students()`.

**Input:** A student ID, first name, last name, or part of a name.

**Matching behavior:** Exact ID matches take priority. Otherwise a partial,
case-insensitive ID match is tried, followed by a case-insensitive partial
match against the combined display name, first name, and last name. It can
return multiple students.

**Output:** Matching rows replace the table contents. The page shows a match
count, or “Student not found.” `Show All` restores the complete set.

**Behind the scenes:** `algorithms/searching.py` defines
`linear_search_students()` and `linear_search_all_by_name()`. The service
searches a list from `StudentService.all()` even though the underlying
`StudentDictionary` provides ID-keyed storage.

**Example Scenario:** Searching `Ricamata` can match a student whose last name
is Ricamata; searching `Michael` can match that student's first name.

### Add Student / Register Student

**What is it?** The `+ Add Student` button opens `StudentRegistrationDialog`.

**Purpose and user:** Registrar staff create one student record before the
student can be selected for enrollment.

**How it works:** The dialog collects fields and calls its `register_student()`
handler. It checks that first name, last name, academic program, year level,
and classification are present. It converts a nonempty Admission Year to an
integer. The callback `StudentsPage._register_student()` calls
`StudentService.add()`, which normalizes the ID, checks duplicates and field
rules, creates the `StudentDictionary` entry, then saves `students.json` via
`JsonStorage`. After success the page reloads and redraws the table.

**Input fields:**

| Field | Meaning and actual behavior |
|---|---|
| Student ID | Required unique ID assigned by the registrar. It is trimmed and uppercased by the service. In edit mode it is read-only. This application does not generate IDs or define an official QCU ID format. |
| First Name | Required. Stored separately and used to build the display name. |
| Middle Name (optional) | Optional. Included in the formatted display name if supplied. |
| Last Name | Required. Stored separately and used to build the display name. |
| Admission Year (optional) | Year the student first entered university. It is an integer when supplied; the service accepts 1900 through 2200 and rejects a year later than the configured current academic year. |
| Academic Program | Read-only dropdown from `settings.ACADEMIC_PROGRAMS`. The current choices are editable in `settings.py` and are not asserted to be a complete official QCU catalog. |
| Current Year Level (required) | Read-only dropdown: First through Fifth Year. A suggested value may be filled from Admission Year, but the registrar can select a different value. |
| Student Classification | Read-only dropdown from `STUDENT_CLASSIFICATIONS` (Regular or Irregular); separate from year level. |
| Email (optional) | Optional text stored on the student record. The current service does not check its format. It is not displayed in the Student Records table or Student Information dialog. |

**Academic-year distinctions:** `CURRENT_ACADEMIC_YEAR` is centrally set to
`2026` in `settings.py`; its display label is `2026-2027`. It is not entered
for each student. `year_level_for()` estimates level from
`current_academic_year - admission_year`, mapping offsets to the configured
year-level list and capping at Fifth Year. The form fills this estimate while
typing Admission Year until a year-level choice is made. Existing students
with a year level are treated as manually set during edit. The registrar can
correct it because progression may not be automatic.

The Expected Cohort Period is derived only when the program has a configured
duration in `ACADEMIC_PROGRAM_DURATIONS_YEARS`. That mapping is currently empty,
so the dialog states that duration is not configured; no period is inferred.

**Output and storage:** `StudentService` returns the student record. JSON stores
student identity, separated name fields, optional email, admission year,
program, current year level, classification, and completed course codes.
`cohort_period` is derived and removed before persistence.
`completed_courses` is stored separately from active enrollments.

**New students and transferees:** A first-year student can be registered by
entering the registrar-assigned Student ID and choosing First Year. A
transferee can also be registered with the registrar's assessed year level and
Regular or Irregular classification. The current model has no separate
admission-type/transferee field and does not assign an ID to an applicant who
has not received one. The repository does not establish an official temporary
ID format, so no temporary generator is invented; the registrar must enter an
ID assigned under the university's process.

**Example Scenario:** The registrar enters the ID assigned to Ana by the
registrar's office, enters her first and last names, picks a configured program
and year level, and leaves Admission Year empty if it is unknown. The saved
record appears in the table after the service successfully persists it.

### Edit Student

**What is it?** The Edit Student button opens the same form with values filled
from the selected record. Double-clicking is for viewing; it does not open edit.

**Purpose and user:** The registrar corrects academic or contact details while
keeping the same student identity.

**How it works:** `StudentsPage.edit_student()` reads the selected ID and opens
`StudentRegistrationDialog` with the student. ID is read-only. Saving calls
`StudentsPage._update_student()` and `StudentService.update()`, then persists
and refreshes the table. The dictionary update retains `completed_courses`.

**Input/output:** The same fields as registration, except Student ID cannot be
changed. A successful save updates the table; invalid required fields or an
invalid year/classification are reported in a dialog.

**Example Scenario:** A registrar corrects a student's classification from
Regular to Irregular, saves, and sees the revised value in the table.

### View Student Information and completed courses

**What is it?** Double-clicking a row opens `ViewStudentDialog`.

**Purpose:** It provides more detail than the compact table, including Admission
Year, expected cohort period status, program, year level, classification, and
completed courses.

**Add Completed Course:** This button opens `AddCompletedCourseDialog`, whose
Course dropdown is populated from the current catalog. Add Course passes the
selected course code to `StudentService.add_completed_course()`. It is saved in
the student's `completed_courses` set and persisted to `students.json`. This
field supports prerequisite checks; it is not an active enrollment. The dialog
does not provide a remove-completed-course control. After adding one, the open
Student Information dialog is not rebuilt; close and reopen the details to see
the newly saved completed-course list.

**Example Scenario:** After verifying a student completed CS101, the registrar
opens Student Information, chooses CS101 in Add Completed Course, and saves it
to the completed-course set. Enrollment in a course requiring CS101 can then
pass that prerequisite check.

### Delete Student

**What is it?** Removes the selected student record after confirmation.

**How it works:** The confirmation includes ID, display name, and the current
active-enrollment count. On confirmation, `StudentsPage.delete_student()` calls
`EnrollmentService.drop_all_for_student()` first, then
`StudentService.remove()`. Both enrollment records and course roster sets are
updated before the student is removed and persisted. If saving fails, the
service rollback paths report the error. The table is reset to all students on
success.

**Example Scenario:** Before removing a student with two active registrations,
the registrar sees a warning showing the count. Confirmation drops both
registrations and updates their two course rosters before deleting the student.

**Important:** Deleting a student also removes their active enrollments. The
student's completed-course history is part of the deleted student record and
does not remain as a separate transcript.

## D. Data Structures and Algorithms

- **StudentDictionary — `data_structures/student_dictionary.py`:** This
  dictionary maps a student ID to that student's name and record fields. It is
  appropriate for direct ID lookup and duplicate-ID checks. `StudentService`
  uses `add_student(student_id, name)`, `get_student(student_id)`,
  `student_exist(student_id)`, and `update_student(student_id, **changes)`.
  Input is an ID and/or record data; output is the matching record or a success
  boolean. Dictionary access is average O(1). Example: looking up `25-0543`
  retrieves the student without scanning every record.
- **Completed-course set:** Each StudentDictionary record includes a set named
  `completed_courses`. `add_completed_course()` adds a course code and
  `has_completed()` checks it. The set prevents duplicate completion codes and
  supports prerequisite validation. Example: adding CS101 twice leaves one
  CS101 entry.
- **Linear search — `algorithms/searching.py`:**
  `linear_search_students(records, query)` scans the list of student records,
  prioritizing an exact ID, then partial IDs, then partial matches against the
  display, first, or last name. Input is the student list and a query; output
  is a list of matching records. It is O(n) time for n records and O(k) result
  space for k matches. This is used by `StudentService.search_all()` so the
  self-implemented search is observable in the Students workflow.
- **List and JSON records:** `StudentService.all()` returns a list for display,
  search, and persistence. `students.json` stores a list of record objects.
  The list is appropriate for presenting and iterating over the full report;
  the dictionary remains the ID lookup structure.
- No sorting or prerequisite graph traversal is performed by this page.

## Typical User Workflow

1. Open Students.
2. Search by ID/name or click Show All.
3. Click + Add Student and enter the required identity and academic fields.
4. Optionally enter Admission Year and Email; choose the program, year level,
   and classification from the dropdowns.
5. Click Register Student and confirm the saved row appears.
6. To review details, double-click the row. Add a completed course only when
   the registrar has verified that completion.
7. To correct data, select the row and click Edit Student.
8. To remove a student, select the row, click Delete Student, and confirm the
   displayed active registrations will be dropped too.

## How to Explain This Page During the Presentation

“The Students page is for registrar staff to maintain student records. The
search uses a linear scan and can find exact or partial IDs and partial names.
The form stores names separately, uses configured academic dropdowns, and keeps
completed courses separate from active enrollment. Editing preserves that
completed-course set. Deleting a student first removes their active
registrations so the course rosters stay consistent.”

## Possible Questions and Answers

**Q: Is Admission Year the same as the current academic year?**

A: No. Admission Year is when that student began. The current academic year is
a central setting shared by the application.

**Q: Is year level the student's classification?**

A: No. Year level is First through Fifth Year; classification is Regular or
Irregular. They are stored independently.

**Q: Does the system automatically know the student's cohort period?**

A: Only if a duration has been configured for the selected program. The current
duration map is empty, so the interface does not calculate a period.

**Q: How does search match IDs and surnames?**

A: `linear_search_students()` scans records, prioritizes an exact ID, then
tries partial IDs, followed by the combined, first, and last name fields
without case sensitivity.

**Q: What happens to enrollments if a student is deleted?**

A: The page drops the student's active enrollment pairs first, updating the
enrollment list and course rosters, then deletes the student record.
