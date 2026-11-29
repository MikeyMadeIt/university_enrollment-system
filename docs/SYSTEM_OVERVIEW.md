# System Overview

## Background and problem

The CC104 Case Study #3 project is a small desktop system for organizing
university student and course-registration records. It addresses slow manual
lookup, duplicate registration, prerequisite mistakes, capacity overbooking,
and disconnected enrollment reports.

## Objectives

- Give registrar staff one desktop interface for student records, the course
  catalog, enrollment transactions, and reports.
- Keep JSON persistence, business rules, data structures, algorithms, and UI in
  separate modules.
- Enforce duplicate, prerequisite, and capacity checks during enrollment.
- Make the required data structures and algorithms observable on live data.
- Keep active enrollment references and course roster caches consistent.

## Intended users

The primary user is a university registrar or authorized administrative staff
member. Student records are managed data; students do not log in or perform
self-service actions in this application.

## Scope

The application manages student identity and academic profile fields, available
courses and prerequisite relationships, active enrollments and drops, record
review, reports, and CSV export. It does not manage accounts/authentication,
course timetables, class sections, tuition, grades, term history, or official
program policy. Program options are editable examples, not an official catalog.

## Main features

- Student registration, search by ID/name, view, edit, deletion, completed
  course records, and academic profile fields.
- Course catalog add/edit/delete safeguards, prerequisite management, roster
  review, capacity, and available-slot counts.
- Enrollment validation and drop operations with JSON persistence.
- Dashboard totals and capacity summary.
- Enrollment-record review and student enrollment lookup.
- Student, course-capacity, and active enrollment reports; CSV export.
- Live DFS/BFS/BFS-level/topological-order demonstrations and a data integrity
  checker on Reports.

## Architecture and data flow

`ui/app.py` creates one `JsonStorage`, then `StudentService`, `CourseService`,
`EnrollmentService`, and `ReportService`. The main window receives these
services and builds the six navigable pages. UI code sends actions to services;
services enforce rules and use the repository's dictionaries, set, list, and
algorithm modules. Services persist records through `JsonStorage`.

`students.json` stores student identity/profile and completed-course history.
`courses.json` stores catalog fields, prerequisite codes, and a roster cache.
`enrollments.json` stores active student/course pairs and timestamps and is the
source of truth for active rosters; course enrolled sets are derived in memory.
Recognized legacy student/course keyed dictionaries are normalized on load and
backed up as `.bak` before their first canonical list save. Invalid JSON is
reported by storage/integrity diagnostics and is never replaced with an empty
collection.
At load time, invalid student/course references, duplicates, and entries beyond
capacity are excluded from active structures. The integrity checker inspects
persisted rows to report those issues rather than treating excluded rows as
valid enrollments. It also identifies active records whose completed-course
history does not satisfy their prerequisite dependencies.

## Sidebar page responsibilities

| Page | Purpose |
|---|---|
| Dashboard | Overview of live record totals and course capacity. |
| Students | Maintain student master records and academic profile. |
| Courses | Maintain the available course catalog and course rosters. |
| Enrollments | Process new registration transactions. |
| Records | Review active enrollment rows and search a student's registrations. |
| Reports | Review/export summaries and inspect actual prerequisite algorithms/data integrity. |

See [SYSTEM_USER_GUIDE.md](SYSTEM_USER_GUIDE.md) for the end-to-end workflow.
