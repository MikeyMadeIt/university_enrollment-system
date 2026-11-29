# Data Dictionary

JSON files use UTF-8, arrays of objects, and are stored under `data/`. New files
use the fields below. Loaders also accept documented older aliases.

## Student (`students.json`)

| Field | Type | Meaning |
|---|---|---|
| `student_id` | string | Unique normalized student record key. Legacy alias: `id`. |
| `first_name` | string | Student first name. |
| `middle_name` | string | Optional middle name. |
| `last_name` | string | Student last name. |
| `name` | string | Combined display name retained for compatibility/search. Legacy records may contain only this field. |
| `email` | string | Optional contact email. |
| `cohort_year` | integer or null | Admission/cohort start year. Legacy alias: `admission_year`. |
| `cohort` | derived string | Expected period, such as `2025-2029`; calculated from start year plus four years and not separately authoritative. |
| `academic_program` | string | Selected program name; options come from `settings.py`. |
| `year_level` | string | Current year-level label, estimated or corrected by registrar. |
| `classification` | string | `Regular` or `Irregular`. |
| `completed_courses` | array of course codes | Prior completion history used for prerequisite validation; separate from active registration. |

Legacy `enrolled_courses` may exist in old files. It is not converted to
completed history; current active registrations are taken from
`enrollments.json`. Invalid/legacy records should be reviewed with the integrity
checker before being edited.

## Course (`courses.json`)

| Field | Type | Meaning |
|---|---|---|
| `course_code` | string | Unique catalog key. Legacy alias: `code`. |
| `title` | string | Course title. Legacy alias: `name`. |
| `capacity` | positive integer | Maximum number of active registrations. |
| `prerequisites` | array of course codes | Required previously completed courses. |
| `enrolled` | in-memory set | Derived roster; not persisted in the catalog file. |
| `enrolled_count` | derived integer | Current active roster size. |
| `available_slots` | derived integer | `capacity - enrolled_count`. |
| `enrollment_percent` | derived number | Enrollment divided by capacity times 100. |

## Active enrollment (`enrollments.json`)

| Field | Type | Meaning |
|---|---|---|
| `student_id` | string | Reference to an existing student. |
| `course_code` | string | Reference to an existing course. |
| `timestamp` | ISO-8601 string or null | Local-time enrollment timestamp when created. Legacy entries may omit it. |

The normalized pair `(student_id, course_code)` is unique while active. Dropping
removes that pair from the active list and set; the application does not preserve
a historical drop log.

## System settings

`settings.py` stores `CURRENT_ACADEMIC_YEAR`, configurable initial academic
program options, classification options, and year-level labels. The current
academic year is represented by its starting year (2026 means 2026–2027).
