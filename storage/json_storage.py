
"""JSON file persistence for the enrollment system."""

import json
import os
import shutil
import tempfile


class JsonStorage:
    """Simple read/write wrapper around JSON files in a base directory."""

    def __init__(self, base_dir="data"):
        self.base_dir = base_dir
        self.read_issues = []
        self.migrations = []
        os.makedirs(self.base_dir, exist_ok=True)

    def _path(self, filename):
        return os.path.join(self.base_dir, filename)

    def load(self, filename, default=None):
        """Load JSON list/dict. Returns `default` (or []) if missing/corrupt."""
        path = self._path(filename)
        fallback = [] if default is None else default
        if not os.path.exists(path):
            return fallback
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError) as exc:
            self.read_issues.append({"file": filename, "error": str(exc)})
            return fallback

        if not isinstance(data, (list, dict)):
            self.read_issues.append({"file": filename, "error": "Unsupported JSON root type"})
            return fallback
        if isinstance(fallback, list) and isinstance(data, dict):
            normalized = self._legacy_records(filename, data)
            if normalized is not None:
                self.migrations.append({"file": filename, "from": "keyed object",
                                        "to": "record list", "persisted": False})
                return normalized
            self.read_issues.append({"file": filename, "error": "Unexpected JSON root shape"})
            return fallback
        if isinstance(fallback, dict) and isinstance(data, list):
            return data
        if isinstance(fallback, (list, dict)) and not isinstance(data, type(fallback)):
            self.read_issues.append({"file": filename, "error": "Unexpected JSON root shape"})
            return fallback
        return data

    @staticmethod
    def _legacy_records(filename, data):
        """Convert recognized keyed student/course files without dropping fields."""
        if filename not in ("students.json", "courses.json", "enrollments.json"):
            return None
        collection = {"students.json": "students", "courses.json": "courses",
                      "enrollments.json": "enrollments"}[filename]
        if isinstance(data.get(collection), list):
            return ([dict(row) for row in data[collection]]
                    if all(isinstance(row, dict) for row in data[collection]) else None)
        rows = []
        for key, value in data.items():
            if not isinstance(value, dict):
                return None
            row = dict(value)
            if collection == "students":
                row.setdefault("student_id", str(key))
            elif collection == "courses":
                row.setdefault("course_code", str(key))
            else:
                pair = str(key).replace("/", "::").split("::", 1)
                if len(pair) != 2:
                    return None
                row.setdefault("student_id", pair[0])
                row.setdefault("course_code", pair[1])
            rows.append(row)
        return rows

    def save(self, filename, data):
        path = self._path(filename)
        migration = None
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as source:
                    previous = json.load(source)
            except (json.JSONDecodeError, OSError) as exc:
                raise ValueError(f"Refusing to overwrite unreadable {filename}: {exc}") from exc
            existing_rows = previous if isinstance(previous, list) else None
            if not isinstance(previous, type(data)):
                normalized = self._legacy_records(filename, previous) if isinstance(previous, dict) else None
                if normalized is None or not isinstance(normalized, type(data)):
                    raise ValueError(
                        f"Refusing to overwrite {filename} with an unexpected JSON shape; "
                        "the existing file was preserved"
                    )
                migration = {"file": filename, "from": "keyed object",
                             "to": "record list", "persisted": True}
                existing_rows = normalized
            if existing_rows is not None and not self._recognized_records(filename, existing_rows):
                raise ValueError(
                    f"Refusing to overwrite {filename}: it contains unrecognized records; "
                    "review the integrity report and repair the source file first"
                )
            backup_path = path + ".bak"
            shutil.copy2(path, backup_path)
        temporary_path = None
        try:
            fd, temporary_path = tempfile.mkstemp(dir=self.base_dir, suffix=".tmp")
            os.close(fd)
            with open(temporary_path, "w", encoding="utf-8") as target:
                json.dump(data, target, indent=2)
                target.flush()
                os.fsync(target.fileno())
            os.replace(temporary_path, path)
            if migration:
                self.migrations.append(migration)
        finally:
            if temporary_path and os.path.exists(temporary_path):
                os.unlink(temporary_path)

    @staticmethod
    def _recognized_records(filename, rows):
        """Protect recognized collection files from saves that would drop bad rows."""
        if filename not in ("students.json", "courses.json", "enrollments.json"):
            return True
        for row in rows:
            if not isinstance(row, dict):
                return False
            if filename == "students.json":
                student_id = row.get("student_id", row.get("id"))
                has_name = row.get("name") or (
                    row.get("first_name") and row.get("last_name"))
                if not student_id or not has_name:
                    return False
            elif filename == "courses.json":
                code = row.get("course_code", row.get("code"))
                title = row.get("title", row.get("name"))
                try:
                    capacity = int(row.get("capacity", 0))
                except (TypeError, ValueError):
                    return False
                if not code or not title or capacity <= 0:
                    return False
            else:
                student_id = row.get("student_id", row.get("student_id_number", row.get("id")))
                course_code = row.get("course_code", row.get("course_code_id", row.get("course")))
                if not student_id or not course_code:
                    return False
        return True

    # Typed conveniences retained for older service callers.
    def load_students(self):
        rows = self.load("students.json", [])
        return {str(row.get("student_id", row.get("id", ""))).strip().upper(): row
                for row in rows if isinstance(row, dict)
                and str(row.get("student_id", row.get("id", ""))).strip()}

    def load_courses(self):
        rows = self.load("courses.json", [])
        return {str(row.get("course_code", row.get("code", ""))).strip().upper(): row
                for row in rows if isinstance(row, dict)
                and str(row.get("course_code", row.get("code", ""))).strip()}

    def load_enrollments(self):
        return self.load("enrollments.json", [])
