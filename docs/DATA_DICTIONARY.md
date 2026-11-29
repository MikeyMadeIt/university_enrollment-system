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
| `admission_year` | integer or null | Calendar year the student first entered the university. Legacy alias: `cohort_year`. |
| `cohort_period` | derived string | Expected program period, shown only when that program's duration is configured in `settings.py`; not persisted. |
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
| `enrolled` | array in JSON / set in memory | Cached roster rebuilt from active enrollments. `enrollments.json` is authoritative. |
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
program options, optional known program durations, classification options, and
year-level labels. The current academic year is represented by its starting
year (2026 means 2026–2027). Expected year level is the difference between
admission year and current academic-year start, capped at the configured labels;
the registrar can correct it. The estimate does not account for interruption,
transfer credit, or program policy.

Legacy student/course dictionaries keyed by ID/code are normalized to arrays
when loaded. The first save backs up the source as `<filename>.bak` before
writing the canonical array format. Unknown record fields are preserved by the
service layer where possible. Corrupt or unrecognized files are not overwritten.
