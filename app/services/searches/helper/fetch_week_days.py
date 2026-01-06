from datetime import date, timedelta


def fetch_week_ranges(validity_start_date: date, validity_end_date: date | None):
    if not validity_end_date:
        validity_end_date = validity_start_date + timedelta(days=30)

    weeks = []

    first_week_end = validity_start_date + timedelta(days=(6 - validity_start_date.weekday()))
    iso_week_no = validity_start_date.isocalendar().week

    weeks.append({
        "week_number": iso_week_no,
        "start_date": validity_start_date.isoformat(),
        "end_date": min(first_week_end, validity_end_date).isoformat(),
    })

    current_week_start = validity_start_date + timedelta(days=(7 - validity_start_date.weekday()))

    while current_week_start <= validity_end_date:
        week_end = current_week_start + timedelta(days=6)
        iso_week_no = current_week_start.isocalendar().week

        weeks.append({
            "week_number": iso_week_no,
            "start_date": current_week_start.isoformat(),
            "end_date": min(week_end, validity_end_date).isoformat(),
        })

        current_week_start += timedelta(weeks=1)

    return weeks
