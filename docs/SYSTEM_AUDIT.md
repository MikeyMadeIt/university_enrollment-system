# Initial System Audit

**Audit timing:** before implementation changes on branch `dev/mikey`.
**Baseline:** `pytest -q` completed with **22 passed**.

## Current purpose and behavior

The repository is a Python/Tkinter desktop application for maintaining student
records, a course catalog, active course registrations, and enrollment reports.
The architecture points toward a registrar-operated administrative tool, though
the original README does not define its users or workflow. There is no student
authentication or student portal.

`main.py` creates one `JsonStorage` for `data/`, then constructs student, course,
enrollment, and report services and passes those services into the Tkinter app.
The services own the in-memory structures and persist JSON. Pages and dialogs
call services; the service layer uses data structures and algorithms. The three
JSON files currently overlap: `enrollments.json` lists S001/S002/S003, while
`students.json` contains only S001 and `courses.json` contains the catalog.

## Module findings

| Area | Current responsibility and state |
|---|---|
| `main.py`, `ui/app.py`, `ui/main_window.py` | Wire services and open the main window. The window is fixed at 1280×800 with a 1000×650 minimum. Reports and prerequisites page classes are not routed. |
| `ui/components/` | Branding header and fixed-width sidebar. Sidebar currently lists Dashboard, Students, Courses, Enrollments, and Records; Reports is missing. |
| `ui/pages/students_page.py` | Lists students, searches one ID/name result, opens view dialog, records completed courses, and deletes selected students. No edit flow; search UI and service do not support the requested multi-result partial first/last search. |
| `ui/components/dialogs/student_dialogs.py` | Registration asks only ID and combined full name; view dialog shows ID/name/completed courses and can add a completed course. Academic fields and editing are absent. |
| `ui/pages/courses_page.py`, `ui/components/dialogs/course_dialogs.py` | Catalog, keyword search, adding courses with prerequisite selection, roster view, and drops. No edit dialog; table omits prerequisites and available slots. Capacity deletion safety is service-enforced, but UI currently drops roster entries before attempting course deletion. |
| `ui/pages/enrollments_page.py` | Accepts student ID and a course radio selection, invokes enrollment service, and reports errors. It does not refresh catalog counts or provide transaction-record search/drop. Course selections are loaded only when page opens. |
| `ui/pages/records_page.py` | Shows current active enrollment rows and student schedule lookup. It also offers drops, overlapping transaction functionality with Enrollments. “Schedule: TBA” is placeholder text. |
| `ui/pages/dashboard.py` | Displays live counts and courses at or above 80% capacity. No available-slot column or overall capacity summary. |
| `ui/pages/reports_page.py`, `ui/pages/prerequisites_page.py` | Existing report and graph demonstration pages, but not accessible from sidebar/main window. Reports has no CSV export. Prerequisite page exercises DFS/BFS/order but omits levels and cycle errors. |
| `services/student_service.py` | Wraps `StudentDictionary`; persists a reduced ID/name/email/completed schema. Name search calls the original exact, first-match function. Loading ignores split-name and academic fields, and ignores legacy `enrolled_courses`. |
| `services/course_service.py` | Wraps `CourseDictionary`, keyword search, prerequisite graph/order, and catalog persistence. Add validates basic fields and prerequisites; no edit operation. Load ignores malformed rows without surfacing a diagnostic. |
| `services/enrollment_service.py` | Uses `EnrollmentSet` for active pairs and `EnrollmentList` for active records; checks student/course, duplicate, completed course, prerequisites, and capacity, then updates and saves. It accepts persisted enrollments with missing student references; invalid course references enter the set/list but not the course roster. |
| `services/report_service.py` | Joins active enrollment rows to student/course records and uses custom bubble sort. Missing references are rendered as “Unknown”. |
| `data_structures/` | Student and course dictionaries, enrollment transaction list, and enrollment-pair set are implemented and used by services. Course roster is a second in-memory copy of active enrollment state. |
| `algorithms/` | Linear-search helpers, two bubble sorts, prerequisite graph builder, iterative DFS, list-queue BFS and levels, and DFS-based topological ordering. Most are integrated, but partial student search and the course-capacity sort have no product workflow. Topological sorting does not detect cycles. |
| `storage/json_storage.py` | Reads/writes JSON. Read/parse/root-shape failures silently return a default, so a later save can overwrite corrupted/unrecognized data. Writes are direct, not atomic. |
| `utils/validators.py` | Empty; no centralized validation implementation. |
| `tests/` | Uses pytest. Baseline has 22 passing tests over algorithms, service basics, page routing, storage, dashboard, and reports. Coverage omits corruption preservation, integrity diagnostics, legacy migration, edit flows, cycle detection, and many requested end-to-end cases. |
| `docs/` | Contains extensive pseudocode and two empty documents (`complexity_analysis.md`, `technical_report.md`). There is no user guide, implementation map, data dictionary, or workflow document. |

## Implemented features

- Registrar-style student and course records in JSON.
- Duplicate checks for student IDs, course codes, and active student/course pairs.
- Course capacity checks and prerequisite validation based on completed courses.
- Add/drop enrollment service operations and active record persistence.
- Student/course lookup structures, custom search/sort functions, prerequisite graph traversals.
- Dashboard totals/capacity warning list and report joining/sorting services.
- Existing pytest tests pass at baseline.

## Incomplete, disconnected, or risky features

- Student record fields are limited to ID, combined name, email, and completed courses. No cohort, program, year level, or classification.
- Student edit and multi-result ID/partial name search are absent. Delete UI drops active enrollments, but deletion itself is not coordinated by the service.
- Course edit is absent; table does not show available slots or prerequisites.
- Page-level enrollment records/filtering, refresh after transactions, and report CSV export are absent. Existing Reports and Prerequisite pages are disconnected.
- The `bubble_sort_courses_by_capacity` implementation is tested but not used by the application.
- Prerequisite graph construction silently omits missing prerequisite codes; topological sort returns a sequence even for cyclic graphs.
- Loading active enrollments does not verify both referenced records. Capacity/roster counts can diverge, and course roster is persisted only indirectly by rebuilding from enrollment rows.
- Removing a course can be preceded by destructive drops in the UI; if the service then refuses deletion due to active enrollments, those registrations have already been lost.
- `JsonStorage.load` hides corruption and wrong root types; malformed records are skipped by services without a backup or visible error.
- Student data has an `enrolled_courses` legacy field that the service does not use. It must not be treated as completed work or silently reclassified.
- Existing sample enrollment rows reference absent students S002 and S003. The initial student/course/enrollment files are inconsistent.
- Fixed geometry and no page-level scrolling risk clipped content. Several dialogs use fixed dimensions and cannot resize.
- A “Schedule: TBA” placeholder is presented as schedule information even though schedules are not modeled.

## Data consistency model observed

The intended runtime source for active registrations is `enrollments.json`,
loaded into an `EnrollmentSet` and `EnrollmentList`; course roster sets are
rebuilt as a cache. Student `completed_courses` are separate. However, the
loader currently retains dangling references, so the three files are not
validated as a coherent snapshot. Course capacity is checked against active
set membership, but UI/service call ordering can still create inconsistencies.

## Case Study #3 requirement assessment at baseline

| Requirement | Initial status | Evidence / gap |
|---|---|---|
| Registrar-operated desktop scope | PARTIAL | Tkinter administration is present; README does not identify registrar as primary user. |
| Student dictionary and CRUD | PARTIAL | Add/read/delete exist; edit and requested academic fields are missing. |
| Student ID and partial first/last search | NOT COMPLETE | Exact ID and exact combined-name first match only. |
| Course dictionary and catalog actions | PARTIAL | Add/read/delete/search exist; edit and slot display are missing. |
| Enrollment list/set, duplicate/capacity/prerequisite validation | PARTIAL | Service operations exist; invalid loaded references and absent record UI refresh need correction. |
| Prerequisite graph, DFS, BFS, levels, topological order | PARTIAL | Functions exist and are mostly called; cycle detection is absent, pages are disconnected. |
| Custom sorting/search in real workflows | PARTIAL | Report uses bubble sort; course-capacity sort and broader student search are disconnected. |
| Integrity checking and safe JSON recovery | NOT COMPLETE | No integrity checker; JSON errors silently default and risk overwrite. |
| Dashboard, records, reports, CSV | PARTIAL | Dashboard and records exist; Reports page disconnected and no CSV export. |
| Responsive UI and six sidebar pages | NOT COMPLETE | Fixed minimum size; only five pages are navigable. |
| Tests and complete technical/user documentation | PARTIAL | 22 baseline tests pass; requested workflows and documents are absent. |

This is a pre-change snapshot. Later documentation should describe the final
implementation separately and retain this audit as the baseline record.

## Follow-up stabilization audit — 2026-11-29

The application data at the time of the reported failure was a valid legacy
keyed object: students were keyed by student ID and courses by course code. The
current services requested list-shaped collections, and `JsonStorage.load`
returned an empty fallback for these valid legacy roots. On save, the storage
layer correctly refused a list-over-dictionary overwrite. That behavior
protected data but made registration and course creation appear broken. The
same failed loads meant report joins could not resolve existing identities,
producing “Unknown” labels.

`JsonStorage` now recognizes keyed student/course records, normalizes them in
memory without dropping extra fields, and saves the canonical record-array
format with a `.bak` backup of the original. Corrupt and unrecognized files
remain protected. Student name and completed-course aliases are retained;
course prerequisite and roster values are normalized. `enrollments.json` remains
the active-pair source of truth and course rosters are rebuilt from valid active
rows. The current data has 5 students, 3 courses, and 7 enrollment records; all
student/course references resolve after migration. The previously stale CS102
roster cache was synchronized from those rows. No enrollment rows or student
records were removed, and the unused historical CSV was retained because it
overlaps live records and is not a runtime seed source.

Student records now expose Admission Year as the entry year. Expected cohort
period is derived only for programs with an explicitly configured duration;
current academic year is centralized in `settings.py`, and estimated year level
can be corrected by the registrar. The form includes a helper and scrollable
body with a persistent action footer. Records have horizontal scrolling and
explicit empty states; dashboard content scrolls on short windows. Reports has
confirmed integrity repair actions. The visual design and six-page navigation
remain unchanged.

The runtime still requires manual Tkinter verification on a desktop because the
audit environment does not provide the `tkinter` module. The focused migration,
service, report, and integrity tests were run during implementation; the final
suite result is recorded in `TESTING_AND_VALIDATION.md` after final verification.
