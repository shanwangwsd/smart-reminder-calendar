def _getlist(form, key):
    if hasattr(form, "getlist"):
        return form.getlist(key)

    value = form.get(key, [])
    if isinstance(value, list):
        return value
    return [value]


def _pick(values, index, default=""):
    if index < len(values):
        return values[index]
    return default


def parse_event_form_lists(form):
    minute_values = _getlist(form, "reminder_minutes")
    message_values = _getlist(form, "reminder_message")
    checklist_values = _getlist(form, "checklist_items")

    reminders = []

    for index, raw_minutes in enumerate(minute_values):
        raw_minutes = str(raw_minutes).strip()
        if not raw_minutes:
            continue

        reminders.append(
            {
                "minutes_before": int(raw_minutes),
                "message": str(_pick(message_values, index, "")).strip(),
            }
        )

    checklist_items = [
        str(item).strip()
        for item in checklist_values
        if str(item).strip()
    ]

    return reminders, checklist_items


def parse_routine_reminder_lists(form):
    repeat_values = _getlist(form, "reminder_repeat_type")
    time_values = _getlist(form, "reminder_time_of_day")
    message_values = _getlist(form, "reminder_message")

    reminders = []

    for index, time_of_day in enumerate(time_values):
        time_of_day = str(time_of_day).strip()
        if not time_of_day:
            continue

        repeat_type = str(_pick(repeat_values, index, "daily")).strip() or "daily"
        message = str(_pick(message_values, index, "")).strip()

        reminders.append(
            {
                "repeat_type": repeat_type,
                "time_of_day": time_of_day,
                "message": message,
            }
        )

    return reminders
