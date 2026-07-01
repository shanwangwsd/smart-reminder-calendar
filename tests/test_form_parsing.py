import unittest

from app.form_parsing import parse_event_form_lists, parse_routine_reminder_lists


class FakeForm:
    def __init__(self, data):
        self.data = data

    def getlist(self, key):
        value = self.data.get(key, [])
        if isinstance(value, list):
            return value
        return [value]


class FormParsingTests(unittest.TestCase):
    def test_event_form_parses_multiple_reminders_and_checklist_items(self):
        form = FakeForm(
            {
                "reminder_minutes": ["10", "60", ""],
                "reminder_message": ["Get ready", "Leave soon", "Ignored"],
                "checklist_items": ["Laptop", "Notebook", ""],
            }
        )

        reminders, checklist_items = parse_event_form_lists(form)

        self.assertEqual(
            reminders,
            [
                {"minutes_before": 10, "message": "Get ready"},
                {"minutes_before": 60, "message": "Leave soon"},
            ],
        )
        self.assertEqual(checklist_items, ["Laptop", "Notebook"])

    def test_routine_form_parses_multiple_reminder_time_points(self):
        form = FakeForm(
            {
                "reminder_repeat_type": ["daily", "weekdays", ""],
                "reminder_time_of_day": ["12:00", "18:30", ""],
                "reminder_message": ["Study words", "Review work", "Ignored"],
            }
        )

        reminders = parse_routine_reminder_lists(form)

        self.assertEqual(
            reminders,
            [
                {
                    "repeat_type": "daily",
                    "time_of_day": "12:00",
                    "message": "Study words",
                },
                {
                    "repeat_type": "weekdays",
                    "time_of_day": "18:30",
                    "message": "Review work",
                },
            ],
        )


if __name__ == "__main__":
    unittest.main()
