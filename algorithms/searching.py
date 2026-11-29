# This file has search functions - finding a specific record in a list.

def linear_search_by_name(records, search_name):
    for record in records:
        if record["name"].lower() == search_name.lower():
            return record
    return None  # wala nahanap


def linear_search_all_by_name(records, search_name):
    """Return every record whose full/first/last name contains the query."""
    query = (search_name or "").strip().casefold()
    if not query:
        return []
    matches = []
    for record in records:
        fields = [record.get("name", ""), record.get("first_name", ""),
                  record.get("last_name", "")]
        if any(query in str(value).casefold() for value in fields if value):
            matches.append(record)
    return matches


def linear_search_students(records, query):
    """Match an exact student ID or partial name fields using a linear scan."""
    query = (query or "").strip()
    if not query:
        return []
    normalized = query.casefold()
    matches = []
    for record in records:
        sid = str(record.get("student_id", record.get("id", "")))
        if sid.casefold() == normalized:
            matches.append(record)
    return matches if matches else linear_search_all_by_name(records, query)

def linear_search_by_id(records_dict, search_id):
    # Preserve the linear-scan requirement even when records are indexed by ID.
    for record_id, record in records_dict.items():
        if record_id == search_id:
            return record
    return None

def search_courses_by_keyword(courses_dict, keyword):
    query = (keyword or "").casefold()
    results = []
    for course_code, info in courses_dict.items():
        if query in str(course_code).casefold() or query in str(info["name"]).casefold():
            results.append((course_code, info))
    return results
