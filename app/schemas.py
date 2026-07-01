from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class ReminderCreate(BaseModel):
    minutes_before: int
    message: Optional[str] = None


class EventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    location: Optional[str] = None
    start_time: datetime
    end_time: datetime
    category: Optional[str] = "general"
    reminders: List[ReminderCreate] = []


class ReminderOut(BaseModel):
    id: int
    minutes_before: int
    message: Optional[str]
    status: str

    class Config:
        from_attributes = True


class EventOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    location: Optional[str]
    start_time: datetime
    end_time: datetime
    category: str
    status: str
    reminders: List[ReminderOut]

    class Config:
        from_attributes = True

class DueReminderOut(BaseModel):
    reminder_id: int
    event_id: int
    event_title: str
    event_start_time: datetime
    minutes_before: int
    message: Optional[str]
    reminder_time: datetime


class ChecklistItemCreate(BaseModel):
    content: str


class ChecklistItemOut(BaseModel):
    id: int
    content: str
    is_checked: bool

    class Config:
        from_attributes = True


class ApiEventReminderCreate(BaseModel):
    minutes_before: int
    message: Optional[str] = None


class ApiChecklistItemCreate(BaseModel):
    content: str


class ApiEventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    location: Optional[str] = None
    event_time: datetime
    category: Optional[str] = "general"
    reminders: List[ApiEventReminderCreate] = []
    checklist_items: List[ApiChecklistItemCreate] = []


class ApiEventUpdate(BaseModel):
    title: str
    description: Optional[str] = None
    location: Optional[str] = None
    event_time: datetime
    category: Optional[str] = "general"
    status: Optional[str] = "pending"


class ApiRoutineReminderCreate(BaseModel):
    repeat_type: str = "daily"
    time_of_day: str
    message: Optional[str] = None


class ApiRoutineCreate(BaseModel):
    title: str
    description: Optional[str] = None
    category: Optional[str] = "general"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    ai_enabled: bool = False
    ai_instruction: Optional[str] = None
    reminders: List[ApiRoutineReminderCreate] = []


class ApiRoutineUpdate(BaseModel):
    title: str
    description: Optional[str] = None
    category: Optional[str] = "general"
    status: Optional[str] = "active"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    ai_enabled: bool = False
    ai_instruction: Optional[str] = None


class ApiSettingsUpdate(BaseModel):
    name: Optional[str] = "User"
    gmail_address: Optional[str] = ""
    gmail_app_password: Optional[str] = ""
    ai_provider: Optional[str] = "openai"
    openai_api_key: Optional[str] = ""
    openai_model: Optional[str] = "gpt-4.1-mini"
    gemini_api_key: Optional[str] = ""
    gemini_model: Optional[str] = "gemini-3.5-flash"
