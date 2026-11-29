# Testing and Validation

## Framework and commands

The project uses pytest (`requirements.txt`, `pytest>=7.0` optional). Run all
tests from the repository root:

```sh
python -m pytest -q
```

Syntax validation used:

```sh
python -m compileall -q .
```

## Verification record

| When | Command | Result |
|---|---|---|
| Initial audit, before code changes | `pytest -q` | 22 passed. |
| During implementation | `python -m compileall -q . && pytest -q` | 26 passed, 1 test assertion was corrected for available-slot math; this was not the final result. |
| Verification before follow-up stabilization | `python -m pytest -q` | 290 passed. |
| Follow-up stabilization final suite | `python -m pytest -q` | 296 passed. |
| Syntax check after implementation | `python -m compileall -q .` | Completed successfully. |
| Desktop launch/import check | `import main` | Not available: this Python environment has no `tkinter` module (`ModuleNotFoundError`). Run on a desktop Python installation with Tkinter before demonstration. |

## Test coverage

The fetched branch's pytest suite and audit additions exercise structure operations, linear search and bubble sorting,
prerequisite graph construction/traversal/cycle rejection, student creation and
duplicate rejection, partial name/ID search, updates and completed-course
preservation, course validation/edit/capacity/deletion constraints, enrollment
success/duplicate/full/prerequisite/reference/drop behavior, integrity
diagnostics, JSON round trips, backup/corrupt-overwrite protection, recognized
keyed-object migration with backups, preservation of unknown student/course
fields and completed courses, report joins and ordering, and sidebar routing.

## Expected outcomes

- Invalid or duplicate data raises a clear `ValueError` at the service boundary.
- Search returns all partial name matches and no result for an unmatched query.
- Active enrollment counts and capacity update after enrollment/drop.
- Topological sorting rejects cycles rather than returning a plausible order.
- Integrity checks report duplicate, dangling, capacity, roster, and
  prerequisite issues in persisted data.
- Corrupt JSON remains unchanged when a save is attempted; valid files receive
  a `.bak` before replacement.
- A malformed row inside a recognized collection also blocks saves, so services
  cannot silently drop it when rewriting otherwise valid records.

## Manual verification still needed

This environment has no Tkinter installation, so actual application startup,
visual inspection at small dimensions, and interactive dialog behavior need
manual team verification. The test suite includes page-routing structure checks
but does not simulate a real desktop display or end-to-end mouse interaction.
`python -m compileall -q .` completed successfully, and `git diff --check`
reported no whitespace errors. A read-only service check against the current
runtime dataset loaded 5 students, 3 courses, and 7 active enrollment rows;
all report references resolved and the integrity checker returned no issues.
