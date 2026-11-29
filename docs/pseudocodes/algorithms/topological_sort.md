TOPOLOGICAL SORT

    START
    INPUT graph
    CREATE a state map for unseen, in-progress, and completed courses
    CREATE an empty result list
    FOR each course in the graph
        VISIT the course
    END FOR
    REVERSE the result list
    RETURN the result list
    END
 
VISIT a course

    IF the course is in-progress THEN
        REPORT a prerequisite cycle
    END IF
    IF the course is completed THEN
        STOP
    END IF
    MARK the course in-progress
    FOR each next course of this course (none if it has no entry)
        VISIT the next course
    END FOR
    MARK the course completed
    ADD the course to the END of the result list
    END
