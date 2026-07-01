def build_reminder_email(event, reminder) -> str:
    checklist_lines = []

    for item in event.checklist_items:
        if item.is_checked:
            checklist_lines.append(f"✅ {item.content}")
        else:
            checklist_lines.append(f"⬜ {item.content}")

    if checklist_lines:
        checklist_text = "\n".join(checklist_lines)
    else:
        checklist_text = "No checklist items."

    base_message = reminder.message or "It's time for your event."
    location = event.location or "No location"
    if reminder.reminder_type == "scheduled":
        schedule_info = f"🔁 {reminder.repeat_type} at {reminder.time_of_day}"
    else:
        schedule_info = f"⏳ {reminder.minutes_before} minutes before event"

    return f"""📅 {event.title}

{base_message}

{schedule_info}

----------------------------

📍 Location
{location}

⏰ Start Time
{event.start_time}

----------------------------

Checklist:
{checklist_text}

----------------------------

You've got this.
"""


def build_routine_reminder_email(routine, reminder, ai_content: str = "") -> str:
    display_message = ai_content or reminder.message or "It's time for your routine."
    date_range = "No date range"

    if routine.start_date or routine.end_date:
        start = routine.start_date or "Any start date"
        end = routine.end_date or "Any end date"
        date_range = f"{start} - {end}"

    return f"""🔁 {routine.title}

Message:
{display_message}

----------------------------

Schedule:
{reminder.repeat_type} at {reminder.time_of_day}

Date Range:
{date_range}

Category:
{routine.category}

Description:
{routine.description or "No description"}
"""
