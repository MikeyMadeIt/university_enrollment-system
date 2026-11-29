# System User Guide

## Install and run

Use Python 3 with Tkinter installed. The application has no third-party runtime
dependencies. Install pytest only if tests are needed (`python -m pip install
pytest`), then launch from the project root:

```sh
python main.py
```

The normal application user is registrar staff. There is no student login or
student portal.

## Sidebar pages

- **Dashboard:** live student/course/enrollment totals, total course capacity,
  enrolled count, available slots, and courses at 80% or greater capacity.
- **Students:** search by exact student ID or partial first/last/full name;
  register, view, edit, and delete student records. Use **Show All** to restore
  the full list. Double-click a row to view completed courses and academic data.
- **Courses:** add an entry to the university's available course catalog, edit
  or safely delete a selected course, see capacity/enrollment/available slots
  and prerequisites, and double-click to review the enrolled roster or drop a
  student. Courses with active students or dependent courses cannot be deleted.
- **Enrollments:** select a student ID and an available course, then submit.
  The service checks references, prior completion, duplicate registration,
  prerequisites, and capacity. A full course is disabled in the selection list.
- **Records:** review active enrollment records and look up a student's active
  course registrations. This is a review page; new enrollments are processed on
  Enrollments and student drops are performed from the course roster.
- **Reports:** select Enrollment, Student, or Course Capacity report; refresh,
  sort enrollment output, and export the displayed report to CSV. The integrity
  check reports malformed records, dangling references, duplicate pairs,
  capacity violations, roster mismatches, invalid prerequisite references,
  active prerequisite violations, and prerequisite cycles. The algorithm
  controls traverse the current catalog.

## Register a student

1. Open Students and choose **+ Add Student**.
2. Enter a unique student ID and first and last name. Middle name and email are
   optional.
3. Admission Year means the calendar year the student first enrolled (for
   example, `2026`), not the current academic year or a four-year range. The
   form labels this field optional and validates a provided value.
4. Select an academic program, current year level, and Regular/Irregular
   classification. Program choices are configurable examples in `settings.py`,
   not an official verified QCU catalog.
5. `CURRENT_ACADEMIC_YEAR` is the central current academic-year start (currently
   `2026`, displayed as `2026-2027`). When configured and Admission Year is
   provided, the form estimates year level from their year difference; the
   registrar can correct it. If the setting is unavailable, no level is
   estimated and the registrar must select one.
6. An Expected Cohort Period is displayed only when that program's duration is
   explicitly configured in `ACADEMIC_PROGRAM_DURATIONS_YEARS`. No duration is
   assumed by default.
7. Submit. Search by ID, first name, or surname to confirm the record.

Legacy records with a combined `name` are loaded and split into first/middle/last
parts where possible. The original display name and completed-course set are
retained. Year-level calculation is an estimate and does not account for leave,
accelerated study, program duration changes, transfer credit, or academic
standing policy.

## Manage courses

Add Course creates a catalog entry, not a student enrollment. Enter a unique
course code, name, positive integer capacity, and any existing prerequisite
courses. Select a row and use Edit Selected to change details; existing roster
members remain intact. Capacity cannot be reduced below active enrollment.
Course deletion is refused when it has active students or is referenced as a
prerequisite. Available slots equal capacity minus active enrollment count.

## Process an enrollment

1. Open Enrollments and enter the student's ID. **Check Student** can confirm
   the record; submission also performs this check.
2. Select a course with available slots. The list shows capacity and direct
   prerequisite codes.
3. Submit the transaction. The service checks student/course existence,
   duplicate pair, completed-course duplication, prerequisite completion, and
   capacity before updating the active set, record list, roster cache, and JSON.
4. Review the resulting count on Dashboard, Courses, Records, or Reports.

To drop a student, open Courses, double-click the course, select the roster row,
and choose Drop Student. The active pair, record row, and course roster are
updated together. A dropped record is no longer in the active enrollment file;
historical drop transactions are not retained.

## View and export records

Records lists active registrations, not a permanent transaction history. Search
there by student ID to review that student's current registrations. Reports can
join active registrations to student/course names and sort by student name,
course name, ID, or course code. Choose a report type and Export CSV to write a
comma-separated copy to a location selected in the dialog.

## Common errors

- **Student ID already exists:** search the ID and edit the existing record.
- **Course code already exists:** open the existing catalog row and edit it.
- **Course is full:** choose another course or review capacity; do not exceed
  the configured limit.
- **Prerequisites not met:** check the course's prerequisite list and add
  completed-course history only when registrar records support it.
- **Cannot delete a course:** remove dependent-course references first or drop
  active registrations through the roster; the application will not silently
  discard them.
- **Unreadable JSON / integrity issue:** stop editing the affected records and
  inspect the named JSON file and its `.bak` copy. Storage refuses to overwrite
  an unreadable existing file. Recognized legacy student/course dictionaries are
  normalized on load and backed up on their first canonical save.
