import unittest
from datetime import datetime
from types import SimpleNamespace

from app.api_serializers import (
    serialize_event,
    serialize_routine,
    serialize_settings,
)


class ApiSerializerTests(unittest.TestCase):
    def test_serialize_event_returns_nextjs_friendly_shape(self):
        event = SimpleNamespace(
            id=1,
            title="背单词",
            description="review words",
            location="home",
            start_time=datetime(2026, 7, 1, 12, 0),
            category="study",
            status="pending",
            reminders=[
                SimpleNamespace(id=10, minutes_before=15, message="start", status="pending")
            ],
            checklist_items=[
                SimpleNamespace(id=20, content="book", is_checked=False)
            ],
        )

        data = serialize_event(event)

        self.assertEqual(data["id"], 1)
        self.assertEqual(data["event_time"], "2026-07-01T12:00:00")
        self.assertNotIn("start_time", data)
        self.assertNotIn("end_time", data)
        self.assertEqual(data["reminders"][0]["minutes_before"], 15)
        self.assertEqual(data["checklist_items"][0]["content"], "book")

    def test_serialize_routine_includes_ai_and_reminders(self):
        routine = SimpleNamespace(
            id=2,
            title="日语",
            description="daily vocab",
            category="study",
            status="active",
            start_date=datetime(2026, 7, 1, 0, 0),
            end_date=None,
            ai_enabled=True,
            ai_instruction="生成一句日语提醒",
            reminders=[
                SimpleNamespace(id=30, repeat_type="daily", time_of_day="20:00", message="review", status="pending")
            ],
        )

        data = serialize_routine(routine)

        self.assertEqual(data["id"], 2)
        self.assertEqual(data["start_date"], "2026-07-01")
        self.assertIsNone(data["end_date"])
        self.assertTrue(data["ai_enabled"])
        self.assertEqual(data["reminders"][0]["time_of_day"], "20:00")

    def test_serialize_settings_masks_secret_values(self):
        settings = SimpleNamespace(
            id=1,
            name="User",
            gmail_address="me@example.com",
            gmail_app_password="secret",
            ai_provider="gemini",
            openai_api_key="sk-secret",
            openai_model="gpt-4.1-mini",
            gemini_api_key="gem-secret",
            gemini_model="gemini-3.5-flash",
        )

        data = serialize_settings(settings)

        self.assertEqual(data["ai_provider"], "gemini")
        self.assertTrue(data["has_gmail_app_password"])
        self.assertTrue(data["has_openai_api_key"])
        self.assertTrue(data["has_gemini_api_key"])
        self.assertNotIn("secret", str(data))


if __name__ == "__main__":
    unittest.main()
