import unittest
from types import SimpleNamespace

from app.ai_service import generate_routine_ai_content
from app.email_builder import build_routine_reminder_email


class FakeResponses:
    def __init__(self):
        self.call = None

    def create(self, **kwargs):
        self.call = kwargs
        return SimpleNamespace(output_text="今天背 10 个词就够，重点是开始。")


class FakeClient:
    def __init__(self):
        self.responses = FakeResponses()


class FakeGeminiModels:
    def __init__(self):
        self.call = None

    def generate_content(self, **kwargs):
        self.call = kwargs
        return SimpleNamespace(text="今日の一歩は単語ひとつから。")


class FakeGeminiClient:
    def __init__(self):
        self.models = FakeGeminiModels()


class AIRoutineEmailTests(unittest.TestCase):
    def test_generate_routine_ai_content_uses_user_instruction(self):
        client = FakeClient()
        routine = SimpleNamespace(
            title="背单词",
            description="每天复习英语单词",
            ai_instruction="用温柔但坚定的语气提醒我，不超过40字。",
        )
        reminder = SimpleNamespace(
            repeat_type="daily",
            time_of_day="12:00",
            message="午休前背单词",
        )

        result = generate_routine_ai_content(
            provider="openai",
            api_key="test-key",
            routine=routine,
            reminder=reminder,
            client=client,
        )

        self.assertEqual(result, "今天背 10 个词就够，重点是开始。")
        self.assertIn("用温柔但坚定的语气提醒我", client.responses.call["instructions"])
        self.assertIn("背单词", client.responses.call["input"])
        self.assertIn("午休前背单词", client.responses.call["input"])

    def test_generate_routine_ai_content_supports_gemini_provider(self):
        client = FakeGeminiClient()
        routine = SimpleNamespace(
            title="背日语单词",
            description="每天复习日语单词",
            ai_instruction="请生成一句日语短句和中文解释。",
        )
        reminder = SimpleNamespace(
            repeat_type="daily",
            time_of_day="20:00",
            message="晚上复习",
        )

        result = generate_routine_ai_content(
            provider="gemini",
            api_key="gemini-key",
            routine=routine,
            reminder=reminder,
            client=client,
            model="gemini-3.5-flash",
        )

        self.assertEqual(result, "今日の一歩は単語ひとつから。")
        self.assertEqual(client.models.call["model"], "gemini-3.5-flash")
        self.assertIn("请生成一句日语短句", client.models.call["contents"])
        self.assertIn("背日语单词", client.models.call["contents"])

    def test_generate_routine_ai_content_returns_empty_for_missing_provider_key(self):
        routine = SimpleNamespace(
            title="背单词",
            description="每天复习英语单词",
            ai_instruction="生成一句提醒。",
        )
        reminder = SimpleNamespace(
            repeat_type="daily",
            time_of_day="12:00",
            message="午休前背单词",
        )

        self.assertEqual(
            generate_routine_ai_content(
                provider="gemini",
                api_key="",
                routine=routine,
                reminder=reminder,
            ),
            "",
        )

    def test_routine_email_uses_ai_content_without_technical_label_or_duplicate_message(self):
        routine = SimpleNamespace(
            title="背单词",
            description="每天复习英语单词",
            category="study",
            start_date=None,
            end_date=None,
        )
        reminder = SimpleNamespace(
            repeat_type="daily",
            time_of_day="12:00",
            message="午休前背单词",
        )

        body = build_routine_reminder_email(
            routine,
            reminder,
            ai_content="今天背 10 个词就够，重点是开始。",
        )

        self.assertNotIn("AI Personal Message", body)
        self.assertNotIn("午休前背单词", body)
        self.assertIn("今天背 10 个词就够，重点是开始。", body)


if __name__ == "__main__":
    unittest.main()
