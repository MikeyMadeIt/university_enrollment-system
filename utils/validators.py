"""Small shared validation helpers for service-layer inputs."""


def required_text(value, label):
    text = value.strip() if isinstance(value, str) else ""
    if not text:
        raise ValueError(f"{label} is required")
    return text


def positive_integer(value, label="Capacity"):
    try:
        result = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be an integer") from exc
    if result <= 0:
        raise ValueError(f"{label} must be positive")
    return result


def optional_academic_year(value):
    if value in (None, ""):
        return None
    try:
        year = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("Cohort / admission year must be a valid year") from exc
    if not 1900 <= year <= 2200:
        raise ValueError("Cohort / admission year must be a valid year")
    return year
