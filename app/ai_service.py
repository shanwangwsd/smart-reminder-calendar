import os


DEFAULT_OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
DEFAULT_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")


def generate_routine_ai_content(
    api_key: str,
    routine,
    reminder,
    provider: str = "openai",
    client=None,
    model: str = None,
) -> str:
    if not api_key:
        return ""

    if not routine.ai_instruction:
        return ""

    provider = (provider or "openai").lower()

    if provider == "gemini":
        return _generate_with_gemini(api_key, routine, reminder, client, model)

    return _generate_with_openai(api_key, routine, reminder, client, model)


def _build_routine_prompt(routine, reminder) -> str:
    return (
        f"Routine title: {routine.title}\n"
        f"Routine description: {routine.description or 'No description'}\n"
        f"Routine category: {getattr(routine, 'category', 'general')}\n"
        f"Reminder repeat type: {reminder.repeat_type}\n"
        f"Reminder time of day: {reminder.time_of_day}\n"
        f"Reminder message: {reminder.message or 'No reminder message'}"
    )


def _build_instruction(routine) -> str:
    return (
        "You generate concise personalized email content for a reminder app. "
        "Follow the user's instruction exactly. Do not add greetings or signatures. "
        "Do not quote, repeat, or explain the reminder message; use it only as context.\n\n"
        f"User instruction:\n{routine.ai_instruction}"
    )


def _generate_with_openai(api_key: str, routine, reminder, client=None, model: str = None) -> str:
    if client is None:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model=model or DEFAULT_OPENAI_MODEL,
        instructions=_build_instruction(routine),
        input=_build_routine_prompt(routine, reminder),
    )

    return response.output_text.strip()


def _generate_with_gemini(api_key: str, routine, reminder, client=None, model: str = None) -> str:
    if client is None:
        from google import genai

        client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model or DEFAULT_GEMINI_MODEL,
        contents=f"{_build_instruction(routine)}\n\n{_build_routine_prompt(routine, reminder)}",
    )

    return response.text.strip()


def generate_reminder_message(event, reminder) -> str:
    base_message = reminder.message or "It's time for your event."
    location = event.location or "No location"

    if event.category == "study":
        return f"""📚 Study Reminder

Event: {event.title}
Time: {event.start_time}
Location: {location}

{base_message}

先别想太多，打开资料开始 5 分钟就行。
"""

    if event.category == "job_interview":
        return f"""💼 Interview Reminder

Event: {event.title}
Time: {event.start_time}
Location: {location}

{base_message}

检查简历、项目 README、耳机和网络。深呼吸，按你准备的来。
"""

    if event.category == "life":
        return f"""🌿 Life Reminder

Event: {event.title}
Time: {event.start_time}
Location: {location}

{base_message}

别拖了，先完成最小的一步。
"""

    return f"""🔔 Reminder

Event: {event.title}
Time: {event.start_time}
Location: {location}

{base_message}
"""
