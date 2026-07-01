from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship

from app.database import Base


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    location = Column(String, nullable=True)

    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)

    category = Column(String, default="general")
    status = Column(String, default="pending")  # pending / completed / cancelled

    reminders = relationship(
        "Reminder",
        back_populates="event",
        cascade="all, delete-orphan",
    )

    checklist_items = relationship(
    "ChecklistItem",
    back_populates="event",
    cascade="all, delete-orphan",
    )


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)

    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)

    # relative = event start time - minutes_before
    # scheduled = fixed routine time
    reminder_type = Column(String, default="relative")

    minutes_before = Column(Integer, nullable=True)

    # once / daily / weekdays / weekly
    repeat_type = Column(String, default="once")

    # example: "08:00"
    time_of_day = Column(String, nullable=True)

    # example: 2026-07-01 00:00:00
    start_date = Column(DateTime, nullable=True)

    # example: 2026-08-31 23:59:59
    end_date = Column(DateTime, nullable=True)

    message = Column(Text, nullable=True)
    status = Column(String, default="pending")  # pending / sent / cancelled / failed

    # prevent repeated sending on the same day
    last_sent_at = Column(DateTime, nullable=True)

    event = relationship("Event", back_populates="reminders")


class ChecklistItem(Base):
    __tablename__ = "checklist_items"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)

    content = Column(Text, nullable=False)
    is_checked = Column(Boolean, default=False)

    event = relationship("Event", back_populates="checklist_items")

class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, default="User")
    gmail_address = Column(String, nullable=True)
    gmail_app_password = Column(String, nullable=True)
    ai_provider = Column(String, default="openai")
    openai_api_key = Column(String, nullable=True)
    openai_model = Column(String, nullable=True)
    gemini_api_key = Column(String, nullable=True)
    gemini_model = Column(String, nullable=True)

class Routine(Base):
    __tablename__ = "routines"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String, default="general")
    status = Column(String, default="active")  # active / paused / completed

    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)

    ai_enabled = Column(Boolean, default=False)
    ai_instruction = Column(Text, nullable=True)

    reminders = relationship(
        "RoutineReminder",
        back_populates="routine",
        cascade="all, delete-orphan",
    )


class RoutineReminder(Base):
    __tablename__ = "routine_reminders"

    id = Column(Integer, primary_key=True, index=True)
    routine_id = Column(Integer, ForeignKey("routines.id"), nullable=False)

    repeat_type = Column(String, default="daily")  # daily / weekdays / weekly
    time_of_day = Column(String, nullable=False)   # "08:00"

    message = Column(Text, nullable=True)
    status = Column(String, default="pending")
    last_sent_at = Column(DateTime, nullable=True)

    routine = relationship("Routine", back_populates="reminders")

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)

    target_type = Column(String, nullable=False)  # event / routine
    target_id = Column(Integer, nullable=False)

    trigger_type = Column(String, nullable=False)
    # before_event / once / daily / weekdays / weekly

    minutes_before = Column(Integer, nullable=True)
    scheduled_datetime = Column(DateTime, nullable=True)
    time_of_day = Column(String, nullable=True)

    message = Column(Text, nullable=True)
    status = Column(String, default="active")  # active / paused / sent / failed
    last_sent_at = Column(DateTime, nullable=True)
