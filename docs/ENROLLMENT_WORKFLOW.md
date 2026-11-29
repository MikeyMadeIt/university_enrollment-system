# Enrollment Workflow

The registrar initiates an enrollment from the Enrollments page. The data flow
is:

1. Select a student ID and course code in Tkinter.
2. `EnrollmentService.enroll` normalizes both identifiers and reads the student
   through `StudentService` and course through `CourseService`.
3. Reject if either record is missing.
4. Check `EnrollmentSet` for the `(student_id, course_code)` pair and reject a
   duplicate. Reject a course already listed in the student's completed-course
   history.
5. Build the prerequisite graph and use DFS reachability plus direct course
   prerequisites to identify required courses. Reject with a missing-prerequisite
   message unless required courses are completed.
6. Check enrollment count against capacity and the `CourseDictionary` slot
   operation. Reject a full course.
7. Add the pair to `EnrollmentSet`, add an active record with timestamp to
   `EnrollmentList`, and add the student to the course's in-memory roster.
8. Save the active record list to `enrollments.json`. The UI refreshes the live
   capacity values.

Every failed validation occurs before a persistent enrollment is added. A
defensive roster-capacity failure rolls back the set insertion. The service
checks both normalized references and duplicate status before mutation.

## Dropping a course

From the course's enrolled roster, the registrar confirms a drop. The service
removes the pair from `EnrollmentSet`, removes the student from the course
roster, removes the active row from `EnrollmentList`, and saves
`enrollments.json`. This frees capacity immediately. Drop history is not kept.

## Load-time consistency

At startup, `enrollments.json` is the authoritative source of active pairs.
Loaders skip malformed rows, duplicate pairs, missing student/course
references, and rows that exceed capacity; the course roster is reconstructed
from rows accepted into active structures. Reports → Check Data Integrity
inspects the persisted rows and highlights excluded or inconsistent records.
Student `completed_courses` is distinct and is never removed when an active
enrollment is dropped.
