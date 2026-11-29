# University Enrollment and Course Registration System

**CC104 — Data Structures and Algorithms, Case Study #3**

This is a registrar-based administrative desktop application built with Python,
Tkinter, and JSON files. The university registrar or authorized administrative
staff use it to maintain student records and the course catalog, process and
review active enrollment transactions, monitor capacity, and prepare reports.
Students are the people whose records are managed; this application does not
provide student accounts, authentication, or a self-service portal.

It addresses manual record lookup, duplicate enrollment, prerequisite and
capacity checks, and the difficulty of reconciling enrollment rosters. The
application supports student/course maintenance, active enrollment and drops,
records review, reports/CSV export, and live prerequisite algorithm examples.
It does not model class schedules, tuition, grades, terms, official program
catalog policy, or multiple authenticated roles.

## Registrar workflow

1. Review current totals and capacity on **Dashboard**.
2. Register or update a student record in **Students**.
3. Maintain course catalog entries, capacities, and prerequisites in **Courses**.
4. Process an enrollment in **Enrollments**. The service checks the student,
   course, duplicate status, completed prerequisites, and remaining capacity.
5. Review current active registrations in **Records**; the course roster dialog
   in **Courses** is also where the registrar can drop a student.
6. Use **Reports** to review student, course capacity, or enrollment summaries,
   export the selected report to CSV, inspect data integrity, or demonstrate
   prerequisite graph traversal and ordering.

## Run

Python 3 with Tkinter is required. There are no third-party runtime dependencies.
Pytest is used for the test suite.

```sh
python main.py
```

Run the tests from the repository root:

```sh
python -m pytest -q
```

## Project structure

| Path | Responsibility |
|---|---|
| `main.py`, `ui/app.py` | `main.py` launches the app; `ui/app.py` constructs services and opens the main window. |
| `ui/` | Tkinter window, navigation, pages, and dialogs. |
| `services/` | Student/course/enrollment rules, reports, and integrity checking. |
| `data_structures/` | Student/course dictionaries, enrollment set, and active record list. |
| `algorithms/` | Linear search, bubble sorting, prerequisite graph, DFS, BFS, and topological sort. |
| `storage/` | JSON loading, validation safeguards, backups, and atomic writes. |
| `settings.py` | Central academic-year, program, classification, and year-level settings. |
| `data/` | Persisted student, course, and active enrollment JSON files. |
| `tests/` | Pytest tests for structures, algorithms, services, and persistence. |
| `docs/` | Audit, user guide, data dictionary, workflow, testing, and DSA documentation. |

## Data and configuration notes

`enrollments.json` is the source of truth for active student/course pairs.
Course roster sets are rebuilt from valid enrollment rows when services start;
course capacity is calculated from those active pairs. Completed courses live
on student records and do not count as active enrollments. Before overwriting an
existing valid JSON file, storage writes a `.bak` copy and then replaces the file
atomically. Unreadable JSON is not silently overwritten.

The runtime supports recognized legacy keyed student/course JSON and converts
it safely to the current record-array format when saved, with a `.bak` copy of
the original. The current checked-in dataset has five students, three courses,
and seven active enrollments, preserved from the existing project dataset. No
seed script populates runtime data. The separate historical CSV under `data/`
is not loaded at startup.

Edit `CURRENT_ACADEMIC_YEAR`, `ACADEMIC_PROGRAMS`, and (only for confirmed
program lengths) `ACADEMIC_PROGRAM_DURATIONS_YEARS` in `settings.py`. Admission
Year is the year the student first entered the university; the Expected Cohort
Period is derived only if a program duration is configured.

See [SYSTEM_USER_GUIDE.md](docs/SYSTEM_USER_GUIDE.md),
[SYSTEM_OVERVIEW.md](docs/SYSTEM_OVERVIEW.md), and
[KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md) for operational details.
