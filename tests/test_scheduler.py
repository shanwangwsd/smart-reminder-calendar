from datetime import datetime, timedelta
from types import SimpleNamespace
import sys
import types
import unittest

apscheduler_module = types.ModuleType("apscheduler")
schedulers_module = types.ModuleType("apscheduler.schedulers")
background_module = types.ModuleType("apscheduler.schedulers.background")


class FakeBackgroundScheduler:
    def add_job(self, *args, **kwargs):
        pass

    def start(self):
        pass


background_module.BackgroundScheduler = FakeBackgroundScheduler
sys.modules["apscheduler"] = apscheduler_module
sys.modules["apscheduler.schedulers"] = schedulers_module
sys.modules["apscheduler.schedulers.background"] = background_module

database_module = types.ModuleType("app.database")
database_module.SessionLocal = lambda: None
models_module = types.ModuleType("app.models")
sys.modules["app.database"] = database_module
sys.modules["app.models"] = models_module

from app.scheduler import is_routine_reminder_due


def routine_reminder(
    repeat_type="daily",
    time_of_day="12:00",
    last_sent_at=None,
    routine_start=None,
    routine_end=None,
):
    routine = SimpleNamespace(
        title="Study words",
        start_date=routine_start,
        end_date=routine_end,
        status="active",
    )
    return SimpleNamespace(
        repeat_type=repeat_type,
        time_of_day=time_of_day,
        last_sent_at=last_sent_at,
        routine=routine,
        status="pending",
    )


class RoutineReminderDueTests(unittest.TestCase):
    def test_daily_routine_reminder_is_due_after_its_time(self):
        reminder = routine_reminder(time_of_day="12:00")
        now = datetime(2026, 6, 30, 12, 1)

        self.assertIs(is_routine_reminder_due(reminder, now), True)

    def test_routine_reminder_is_not_due_before_its_time(self):
        reminder = routine_reminder(time_of_day="12:00")
        now = datetime(2026, 6, 30, 11, 59)

        self.assertIs(is_routine_reminder_due(reminder, now), False)

    def test_weekday_routine_reminder_skips_weekends(self):
        reminder = routine_reminder(repeat_type="weekdays", time_of_day="09:00")
        saturday = datetime(2026, 7, 4, 9, 1)

        self.assertIs(is_routine_reminder_due(reminder, saturday), False)

    def test_routine_reminder_respects_routine_date_range(self):
        reminder = routine_reminder(
            time_of_day="12:00",
            routine_start=datetime(2026, 7, 1, 0, 0),
            routine_end=datetime(2026, 7, 31, 23, 59),
        )
        before_range = datetime(2026, 6, 30, 12, 1)
        inside_range = datetime(2026, 7, 1, 12, 1)

        self.assertIs(is_routine_reminder_due(reminder, before_range), False)
        self.assertIs(is_routine_reminder_due(reminder, inside_range), True)

    def test_routine_reminder_only_sends_once_per_day(self):
        reminder = routine_reminder(
            time_of_day="12:00",
            last_sent_at=datetime(2026, 6, 30, 12, 1),
        )
        now = datetime(2026, 6, 30, 20, 0)

        self.assertIs(is_routine_reminder_due(reminder, now), False)

    def test_weekly_routine_reminder_only_sends_after_a_week(self):
        reminder = routine_reminder(
            repeat_type="weekly",
            time_of_day="12:00",
            last_sent_at=datetime(2026, 6, 23, 12, 1),
        )
        six_days_later = datetime(2026, 6, 29, 12, 1)
        seven_days_later = datetime(2026, 6, 30, 12, 1)

        self.assertIs(is_routine_reminder_due(reminder, six_days_later), False)
        self.assertIs(is_routine_reminder_due(reminder, seven_days_later), True)
