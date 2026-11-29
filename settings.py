"""Editable system-wide academic settings."""

CURRENT_ACADEMIC_YEAR = 2026
CURRENT_ACADEMIC_YEAR_LABEL = (
    f"{CURRENT_ACADEMIC_YEAR}-{CURRENT_ACADEMIC_YEAR + 1}"
    if isinstance(CURRENT_ACADEMIC_YEAR, int) else "Not configured"
)
ACADEMIC_PROGRAMS = (
    "Bachelor of Science in Information Technology",
    "Bachelor of Science in Computer Science",
    "Bachelor of Science in Entrepreneurship",
    "Bachelor of Science in Accountancy",
    "Bachelor of Science in Education",
)
STUDENT_CLASSIFICATIONS = ("Regular", "Irregular")
YEAR_LEVELS = ("First Year", "Second Year", "Third Year", "Fourth Year", "Fifth Year")
# Fill in only durations confirmed by registrar policy. No expected period is
# shown for programs whose duration has not been configured.
ACADEMIC_PROGRAM_DURATIONS_YEARS = {}


def cohort_label(admission_year, duration=None):
    """Return a period only when a positive program duration is configured."""
    try:
        year, duration = int(admission_year), int(duration)
    except (TypeError, ValueError):
        return ""
    if duration <= 0:
        return ""
    return f"{year}-{year + duration}"


def year_level_for(admission_year, current_academic_year=CURRENT_ACADEMIC_YEAR):
    """Estimate year level by academic-year offset; registrar may correct it."""
    try:
        admission_year = int(admission_year)
        current_academic_year = int(current_academic_year)
    except (TypeError, ValueError):
        return ""
    if not 1900 <= admission_year <= current_academic_year <= 2200:
        return ""
    offset = current_academic_year - admission_year
    return YEAR_LEVELS[min(offset, len(YEAR_LEVELS) - 1)]
