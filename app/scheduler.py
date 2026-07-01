from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
#from app.ai_service import generate_reminder_message
from app.database import SessionLocal
from app import models
from app.ai_service import generate_routine_ai_content
from app.email_builder import build_reminder_email, build_routine_reminder_email

def is_reminder_due(reminder, now: datetime) -> bool:
    if reminder.reminder_type == "relative":
        if reminder.minutes_before is None:
            return False

        reminder_time = reminder.event.start_time - timedelta(
            minutes=reminder.minutes_before
        )

        return reminder_time <= now

    if reminder.reminder_type == "scheduled":
        if not reminder.time_of_day:
            return False

        if reminder.start_date and now < reminder.start_date:
            return False

        if reminder.end_date and now > reminder.end_date:
            return False

        # avoid sending more than once per day
        if reminder.last_sent_at and reminder.last_sent_at.date() == now.date():
            return False

        hour, minute = map(int, reminder.time_of_day.split(":"))
        scheduled_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)

        if now < scheduled_time:
            return False

        weekday = now.weekday()  # Monday = 0, Sunday = 6

        if reminder.repeat_type == "daily":
            return True

        if reminder.repeat_type == "weekdays":
            return weekday < 5

        if reminder.repeat_type == "weekly":
            return True

        if reminder.repeat_type == "once":
            return True

    return False


def is_routine_reminder_due(reminder, now: datetime) -> bool:
    routine = reminder.routine

    if routine.status != "active":
        return False

    if not reminder.time_of_day:
        return False

    if routine.start_date and now < routine.start_date:
        return False

    if routine.end_date and now > routine.end_date:
        return False

    hour, minute = map(int, reminder.time_of_day.split(":"))
    scheduled_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)

    if now < scheduled_time:
        return False

    if reminder.last_sent_at:
        if reminder.repeat_type == "weekly":
            if now - reminder.last_sent_at < timedelta(days=7):
                return False
        elif reminder.last_sent_at.date() == now.date():
            return False

    weekday = now.weekday()

    if reminder.repeat_type == "daily":
        return True

    if reminder.repeat_type == "weekdays":
        return weekday < 5

    if reminder.repeat_type == "weekly":
        return True

    return False


def send_due_routine_reminders(db, now: datetime, settings):
    reminders = db.query(models.RoutineReminder).join(models.Routine).filter(
        models.Routine.status == "active",
        models.RoutineReminder.status == "pending",
    ).all()

    for reminder in reminders:
        if not is_routine_reminder_due(reminder, now):
            continue

        print("=" * 50)
        print("ROUTINE REMINDER DUE")
        print("Routine:", reminder.routine.title)
        print("Message:", reminder.message)
        print("Time:", reminder.time_of_day)
        print("=" * 50)

        if settings is None:
            print("No user settings found. Email not sent.")
            reminder.status = "failed"
            continue

        from app.email_service import send_email_with_settings

        subject = f"Routine Reminder: {reminder.routine.title}"
        ai_content = ""

        ai_provider = (settings.ai_provider or "openai").lower()
        ai_api_key = settings.gemini_api_key if ai_provider == "gemini" else settings.openai_api_key
        ai_model = settings.gemini_model if ai_provider == "gemini" else settings.openai_model

        if reminder.routine.ai_enabled and reminder.routine.ai_instruction and ai_api_key:
            try:
                ai_content = generate_routine_ai_content(
                    provider=ai_provider,
                    api_key=ai_api_key,
                    routine=reminder.routine,
                    reminder=reminder,
                    model=ai_model,
                )
            except Exception as exc:
                print("AI content generation failed:", exc)

        body = build_routine_reminder_email(
            reminder.routine,
            reminder,
            ai_content=ai_content,
        )
        send_success = send_email_with_settings(settings, subject, body)

        if send_success:
            reminder.last_sent_at = now
            reminder.status = "pending"
        else:
            reminder.status = "failed"

def check_due_reminders():
    db = SessionLocal()

    try:
        now = datetime.now()

        settings = db.query(models.UserSettings).first()

        reminders = db.query(models.Reminder).join(models.Event).filter(
            models.Event.status == "pending",
            models.Reminder.status == "pending",
        ).all()

        for reminder in reminders:
            if is_reminder_due(reminder, now):
                if reminder.reminder_type == "relative":
                    reminder_time = reminder.event.start_time - timedelta(
                        minutes=reminder.minutes_before
                    )
                else:
                    reminder_time = reminder.time_of_day
                print("=" * 50)
                print("REMINDER DUE")
                print("Event:", reminder.event.title)
                print("Message:", reminder.message)
                print("Start time:", reminder.event.start_time)
                print("Reminder time:", reminder_time)
                print("=" * 50)

                subject = f"Reminder: {reminder.event.title}"

                body = build_reminder_email(reminder.event, reminder)

                if settings is None:
                    print("No user settings found. Email not sent.")
                    reminder.status = "failed"
                    continue

                from app.email_service import send_email_with_settings

                send_success = send_email_with_settings(settings, subject, body)

                if send_success:
                    reminder.last_sent_at = now

                    if reminder.reminder_type == "relative" or reminder.repeat_type == "once":
                        reminder.status = "sent"
                    else:
                        reminder.status = "pending"
                else:
                    reminder.status = "failed"

        send_due_routine_reminders(db, now, settings)

        db.commit()

    finally:
        db.close()


scheduler = BackgroundScheduler()


def start_scheduler():
    scheduler.add_job(
        check_due_reminders,
        "interval",
        seconds=30,
        id="check_due_reminders",
        replace_existing=True,
    )

    scheduler.start()
    print("Scheduler started. Checking reminders every 30 seconds.")
