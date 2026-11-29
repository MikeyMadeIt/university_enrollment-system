"""Editable system-wide academic settings."""

CURRENT_ACADEMIC_YEAR = 2026
CURRENT_ACADEMIC_YEAR_LABEL = f"{CURRENT_ACADEMIC_YEAR}-{CURRENT_ACADEMIC_YEAR + 1}"
ACADEMIC_PROGRAMS = (
    "Bachelor of Science in Information Technology",
    "Bachelor of Science in Computer Science",
    "Bachelor of Science in Entrepreneurship",
    "Bachelor of Science in Accountancy",
    "Bachelor of Science in Education",
)
STUDENT_CLASSIFICATIONS = ("Regular", "Irregular")
YEAR_LEVELS = ("First Year", "Second Year", "Third Year", "Fourth Year", "Fifth Year")


def cohort_label(admission_year, duration=4):
    """Return expected cohort years, e.g. 2025-2029 for a four-year program."""
    year = int(admission_year)
    return f"{year}-{year + int(duration)}"


def year_level_for(admission_year, current_academic_year=CURRENT_ACADEMIC_YEAR):
    """Estimate year level by academic-year offset; registrar may correct it."""
    try:
        offset = max(0, int(current_academic_year) - int(admission_year))
    except (TypeError, ValueError):
        offset = 0
    return YEAR_LEVELS[min(offset, len(YEAR_LEVELS) - 1)]
