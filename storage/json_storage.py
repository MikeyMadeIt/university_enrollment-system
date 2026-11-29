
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

        # Callers pass the shape they need as the default (usually a list).
        # A syntactically valid file with the wrong root type is still invalid
        # for that caller, so use its fallback instead of crashing in a service.
        if not isinstance(data, (list, dict)):
            self.read_issues.append({"file": filename, "error": "Unsupported JSON root type"})
            return fallback
        if isinstance(fallback, (list, dict)) and not isinstance(data, type(fallback)):
            self.read_issues.append({"file": filename, "error": "Unexpected JSON root shape"})
            return fallback
        return data

    def save(self, filename, data):
        path = self._path(filename)
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as source:
                    previous = json.load(source)
            except (json.JSONDecodeError, OSError) as exc:
                raise ValueError(f"Refusing to overwrite unreadable {filename}: {exc}") from exc
            if not isinstance(previous, type(data)):
                raise ValueError(f"Refusing to overwrite {filename} with an unexpected JSON shape")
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
        finally:
            if temporary_path and os.path.exists(temporary_path):
                os.unlink(temporary_path)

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
