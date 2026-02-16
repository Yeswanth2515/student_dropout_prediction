def extract_features(semester_records):
    """
    semester_records: list of tuples
    (semester, attendance, gpa, backlogs)
    """

    semesters = sorted(semester_records, key=lambda x: x[0])

    attendances = [s[1] for s in semesters]
    gpas = [s[2] for s in semesters]
    backlogs = [s[3] for s in semesters]

    latest_attendance = attendances[-1]
    latest_gpa = gpas[-1]

    avg_attendance = sum(attendances) / len(attendances)
    avg_gpa = sum(gpas) / len(gpas)

    attendance_drop = (
        attendances[-2] - attendances[-1]
        if len(attendances) > 1 else 0
    )

    gpa_trend = (
        gpas[-1] - gpas[-2]
        if len(gpas) > 1 else 0
    )

    total_backlogs = backlogs[-1]

    return [
        latest_attendance,
        avg_attendance,
        attendance_drop,
        latest_gpa,
        avg_gpa,
        gpa_trend,
        total_backlogs
    ]
