def serialize_datetime(value):
    if value is None:
        return None

    return value.isoformat()


def serialize_date(value):
    if value is None:
        return None

    return value.date().isoformat()


def serialize_event(event):
    return {
        "id": event.id,
        "title": event.title,
        "description": event.description,
        "location": event.location,
        "event_time": serialize_datetime(event.start_time),
        "category": event.category,
        "status": event.status,
        "reminders": [
            serialize_event_reminder(reminder)
            for reminder in event.reminders
        ],
        "checklist_items": [
            serialize_checklist_item(item)
            for item in event.checklist_items
        ],
    }


def serialize_event_reminder(reminder):
    return {
        "id": reminder.id,
        "minutes_before": reminder.minutes_before,
        "message": reminder.message,
        "status": reminder.status,
    }


def serialize_checklist_item(item):
    return {
        "id": item.id,
        "content": item.content,
        "is_checked": item.is_checked,
    }


def serialize_routine(routine):
    return {
        "id": routine.id,
        "title": routine.title,
        "description": routine.description,
        "category": routine.category,
        "status": routine.status,
        "start_date": serialize_date(routine.start_date),
        "end_date": serialize_date(routine.end_date),
        "ai_enabled": routine.ai_enabled,
        "ai_instruction": routine.ai_instruction,
        "reminders": [
            serialize_routine_reminder(reminder)
            for reminder in routine.reminders
        ],
    }


def serialize_routine_reminder(reminder):
    return {
        "id": reminder.id,
        "repeat_type": reminder.repeat_type,
        "time_of_day": reminder.time_of_day,
        "message": reminder.message,
        "status": reminder.status,
    }


def serialize_settings(settings):
    if settings is None:
        return {
            "id": None,
            "name": "User",
            "gmail_address": "",
            "has_gmail_app_password": False,
            "ai_provider": "openai",
            "openai_model": "gpt-4.1-mini",
            "gemini_model": "gemini-3.5-flash",
            "has_openai_api_key": False,
            "has_gemini_api_key": False,
        }

    return {
        "id": settings.id,
        "name": settings.name,
        "gmail_address": settings.gmail_address,
        "has_gmail_app_password": bool(settings.gmail_app_password),
        "ai_provider": settings.ai_provider or "openai",
        "openai_model": settings.openai_model or "gpt-4.1-mini",
        "gemini_model": settings.gemini_model or "gemini-3.5-flash",
        "has_openai_api_key": bool(settings.openai_api_key),
        "has_gemini_api_key": bool(settings.gemini_api_key),
    }
