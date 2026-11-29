# Known Limitations

- This is a single-user local desktop prototype with no authentication,
  authorization roles, concurrent access controls, or remote database.
- Program options are editable examples and are not an officially verified QCU
  program catalog.
- Current year-level calculation uses the admission year and configured current
  academic-year start. It does not model leaves, transfers, failed courses,
  accelerated study, program length differences, or registrar policy; staff may
  correct the year level.
- Course scheduling, sections, timetables, grades, tuition, academic terms, and
  waitlists are outside scope. “Enrollment” is an active course-code pair.
- A dropped enrollment is removed from the active data; there is no permanent
  transaction history or audit trail.
- The current checked-in dataset contains five students, three courses, and
  seven active enrollments. All references resolve and the integrity checker
  currently reports no issues. The separate `data/sample_enrollments.csv` is
  not loaded or seeded by the application and remains a historical file.
- Legacy combined student names are split heuristically on whitespace. The
  result may be wrong for multi-part names and should be reviewed by staff.
- The graph uses prerequisite-to-dependent edges; traversal from a course shows
  downstream dependent courses. The current data model does not enforce a
  specific semester sequence or institution-specific prerequisite policy.
- DFS/BFS visited membership uses lists and enrollment prerequisite validation
  scans multiple graph starting nodes. These choices are suitable for a small
  case-study catalog but could be optimized for large catalogs.
- JSON files are local and lack multi-file transactions. Each individual save
  uses a backup and atomic replace, but a failure between saves to different
  files can still require integrity review.
- Tkinter visual layout has responsive sizing and resizable dialogs, but the
  project still needs manual visual review on the team's target screen sizes.
- The current development environment lacks Tkinter, so the desktop app could
  not be launched or visually smoke-tested during this audit.
- The original student and course JSON files were preserved as local `.bak`
  files during normalization to canonical arrays. These backups are ignored by
  Git and are not additional runtime datasets.
- CSV export is available for the selected report. PDF output and scheduled
  reporting are not implemented.
