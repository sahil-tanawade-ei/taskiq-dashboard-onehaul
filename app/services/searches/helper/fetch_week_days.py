from datetime import date, timedelta


def fetch_week_ranges(days: int = 30):
    today = date.today()
    end_date = today + timedelta(days=days - 1)

    weeks = []

    # ---- First (partial) week ----
    first_week_end = today + timedelta(days=(6 - today.weekday()))
    iso_week_no = today.isocalendar().week

    weeks.append({
        "week_number": iso_week_no,
        "start_date": today.isoformat(),
        "end_date": min(first_week_end, end_date).isoformat(),
    })

    current_week_start = today + timedelta(days=(7 - today.weekday()))

    while current_week_start <= end_date:
        week_end = current_week_start + timedelta(days=6)
        iso_week_no = current_week_start.isocalendar().week

        weeks.append({
            "week_number": iso_week_no,
            "start_date": current_week_start.isoformat(),
            "end_date": min(week_end, end_date).isoformat(),
        })

        current_week_start += timedelta(weeks=1)

    return weeks
