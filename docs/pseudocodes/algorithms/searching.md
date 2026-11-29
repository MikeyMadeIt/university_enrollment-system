LINEAR SEARCH ALL STUDENTS

    START
    INPUT list of student records, ID or name fragment
    SCAN records for an exact case-insensitive student ID
    IF matching IDs exist THEN
        RETURN those records
    END IF
    FOR each record in the list
        IF the query is part of the first, middle, last, or display name
           (ignore upper/lower case) THEN
            ADD the record to results
        END IF
    END FOR
    RETURN the result list
    END
 
LINEAR SEARCH BY ID

    START
    INPUT records stored by ID, ID to find
    SCAN records stored by ID
    RETURN the matching record if found, otherwise RETURN nothing
    END
 
SEARCH COURSES BY KEYWORD

    START
    INPUT courses stored by course code, keyword
    CREATE an empty list of results
    FOR each course code and its course information
        IF the keyword appears in the course name (ignore upper/lower case) THEN
            ADD the course code and its information to the results
        END IF
    END FOR
    RETURN the results
    END
