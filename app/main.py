from app.scheduler import start_scheduler
from typing import List
import calendar
from datetime import date, datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import engine, SessionLocal
from app import models, schemas
from app.form_parsing import parse_event_form_lists, parse_routine_reminder_lists
from app.schema_migrations import ensure_runtime_columns
from app.api_serializers import (
    serialize_event,
    serialize_routine,
    serialize_settings,
)

models.Base.metadata.create_all(bind=engine)
ensure_runtime_columns(engine)

app = FastAPI(title="Smart Reminder Calendar")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
templates = Jinja2Templates(directory="templates")


@app.on_event("startup")
def on_startup():
    start_scheduler()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/api/events")
def api_list_events(db: Session = Depends(get_db)):
    events = db.query(models.Event).order_by(models.Event.start_time).all()
    return [serialize_event(event) for event in events]


@app.post("/api/events", status_code=201)
def api_create_event(
    event_data: schemas.ApiEventCreate,
    db: Session = Depends(get_db),
):
    event = models.Event(
        title=event_data.title,
        description=event_data.description,
        location=event_data.location,
        start_time=event_data.event_time,
        end_time=event_data.event_time,
        category=event_data.category,
        status="pending",
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    for reminder_data in event_data.reminders:
        db.add(
            models.Reminder(
                event_id=event.id,
                reminder_type="relative",
                minutes_before=reminder_data.minutes_before,
                repeat_type="once",
                message=reminder_data.message,
                status="pending",
            )
        )

    for item_data in event_data.checklist_items:
        db.add(
            models.ChecklistItem(
                event_id=event.id,
                content=item_data.content,
            )
        )

    db.commit()
    db.refresh(event)

    return serialize_event(event)


@app.get("/api/events/{event_id}")
def api_get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    return serialize_event(event)


@app.put("/api/events/{event_id}")
def api_update_event(
    event_id: int,
    event_data: schemas.ApiEventUpdate,
    db: Session = Depends(get_db),
):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    event.title = event_data.title
    event.description = event_data.description
    event.location = event_data.location
    event.start_time = event_data.event_time
    event.end_time = event_data.event_time
    event.category = event_data.category
    event.status = event_data.status

    db.commit()
    db.refresh(event)

    return serialize_event(event)


@app.delete("/api/events/{event_id}")
def api_delete_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    db.delete(event)
    db.commit()

    return {"deleted": True}


@app.get("/api/routines")
def api_list_routines(db: Session = Depends(get_db)):
    routines = db.query(models.Routine).order_by(models.Routine.id.desc()).all()
    return [serialize_routine(routine) for routine in routines]


@app.post("/api/routines", status_code=201)
def api_create_routine(
    routine_data: schemas.ApiRoutineCreate,
    db: Session = Depends(get_db),
):
    routine = models.Routine(
        title=routine_data.title,
        description=routine_data.description,
        category=routine_data.category,
        start_date=routine_data.start_date,
        end_date=routine_data.end_date,
        ai_enabled=routine_data.ai_enabled,
        ai_instruction=routine_data.ai_instruction,
        status="active",
    )

    db.add(routine)
    db.commit()
    db.refresh(routine)

    for reminder_data in routine_data.reminders:
        db.add(
            models.RoutineReminder(
                routine_id=routine.id,
                repeat_type=reminder_data.repeat_type,
                time_of_day=reminder_data.time_of_day,
                message=reminder_data.message,
                status="pending",
            )
        )

    db.commit()
    db.refresh(routine)

    return serialize_routine(routine)


@app.get("/api/routines/{routine_id}")
def api_get_routine(routine_id: int, db: Session = Depends(get_db)):
    routine = db.query(models.Routine).filter(models.Routine.id == routine_id).first()

    if routine is None:
        raise HTTPException(status_code=404, detail="Routine not found")

    return serialize_routine(routine)


@app.put("/api/routines/{routine_id}")
def api_update_routine(
    routine_id: int,
    routine_data: schemas.ApiRoutineUpdate,
    db: Session = Depends(get_db),
):
    routine = db.query(models.Routine).filter(models.Routine.id == routine_id).first()

    if routine is None:
        raise HTTPException(status_code=404, detail="Routine not found")

    routine.title = routine_data.title
    routine.description = routine_data.description
    routine.category = routine_data.category
    routine.status = routine_data.status
    routine.start_date = routine_data.start_date
    routine.end_date = routine_data.end_date
    routine.ai_enabled = routine_data.ai_enabled
    routine.ai_instruction = routine_data.ai_instruction

    db.commit()
    db.refresh(routine)

    return serialize_routine(routine)


@app.delete("/api/routines/{routine_id}")
def api_delete_routine(routine_id: int, db: Session = Depends(get_db)):
    routine = db.query(models.Routine).filter(models.Routine.id == routine_id).first()

    if routine is None:
        raise HTTPException(status_code=404, detail="Routine not found")

    db.delete(routine)
    db.commit()

    return {"deleted": True}


@app.get("/api/settings")
def api_get_settings(db: Session = Depends(get_db)):
    settings = db.query(models.UserSettings).first()
    return serialize_settings(settings)


@app.put("/api/settings")
def api_update_settings(
    settings_data: schemas.ApiSettingsUpdate,
    db: Session = Depends(get_db),
):
    settings = db.query(models.UserSettings).first()

    if settings is None:
        settings = models.UserSettings()
        db.add(settings)

    settings.name = settings_data.name
    settings.gmail_address = settings_data.gmail_address
    if settings_data.gmail_app_password:
        settings.gmail_app_password = settings_data.gmail_app_password
    settings.ai_provider = settings_data.ai_provider
    if settings_data.openai_api_key:
        settings.openai_api_key = settings_data.openai_api_key
    settings.openai_model = settings_data.openai_model
    if settings_data.gemini_api_key:
        settings.gemini_api_key = settings_data.gemini_api_key
    settings.gemini_model = settings_data.gemini_model

    db.commit()
    db.refresh(settings)

    return serialize_settings(settings)


@app.get("/api/calendar")
def api_calendar(
    year: int = None,
    month: int = None,
    db: Session = Depends(get_db),
):
    today = date.today()
    year = year or today.year
    month = month or today.month
    return build_calendar_context(db, year, month)


@app.get("/settings")
def settings_page(request: Request, db: Session = Depends(get_db)):
    settings = db.query(models.UserSettings).first()

    return templates.TemplateResponse(
        "settings.html",
        {"request": request, "settings": settings}
    )


@app.post("/web/settings")
def save_settings(
    name: str = Form("User"),
    gmail_address: str = Form(""),
    gmail_app_password: str = Form(""),
    ai_provider: str = Form("openai"),
    openai_api_key: str = Form(""),
    openai_model: str = Form("gpt-4.1-mini"),
    gemini_api_key: str = Form(""),
    gemini_model: str = Form("gemini-3.5-flash"),
    db: Session = Depends(get_db),
):
    settings = db.query(models.UserSettings).first()

    if settings is None:
        settings = models.UserSettings()
        db.add(settings)

    settings.name = name
    settings.gmail_address = gmail_address
    settings.gmail_app_password = gmail_app_password
    settings.ai_provider = ai_provider
    settings.openai_api_key = openai_api_key
    settings.openai_model = openai_model
    settings.gemini_api_key = gemini_api_key
    settings.gemini_model = gemini_model

    db.commit()

    return RedirectResponse(url="/settings", status_code=303)


@app.post("/web/settings/test-email")
def test_email_from_settings(db: Session = Depends(get_db)):
    from app.email_service import send_email_with_settings

    settings = db.query(models.UserSettings).first()

    if settings is None:
        raise HTTPException(status_code=400, detail="Settings not found")

    ok = send_email_with_settings(
        settings=settings,
        subject="Smart Reminder Test Email",
        body=f"Hi {settings.name}, your email settings work."
    )

    if not ok:
        raise HTTPException(status_code=500, detail="Failed to send email")

    return RedirectResponse(url="/settings", status_code=303)


@app.get("/")
def home(
    request: Request,
    year: int = None,
    month: int = None,
    db: Session = Depends(get_db),
):
    today = date.today()
    year = year or today.year
    month = month or today.month
    calendar_context = build_calendar_context(db, year, month)

    return templates.TemplateResponse(
        "index.html",
        {"request": request, **calendar_context}
    )


@app.get("/events")
def events_page(request: Request, db: Session = Depends(get_db)):
    events = db.query(models.Event).order_by(models.Event.start_time).all()
    return templates.TemplateResponse(
        "events.html",
        {"request": request, "events": events},
    )


def build_calendar_context(db: Session, year: int, month: int):
    first_day = datetime(year, month, 1)
    last_day_number = calendar.monthrange(year, month)[1]
    last_day = datetime(year, month, last_day_number, 23, 59, 59)
    month_matrix = calendar.monthcalendar(year, month)

    cells = []
    for week in month_matrix:
        week_cells = []
        for day_number in week:
            week_cells.append(
                {
                    "day": day_number,
                    "date": date(year, month, day_number) if day_number else None,
                    "entries": [],
                }
            )
        cells.append(week_cells)

    cells_by_date = {
        cell["date"]: cell
        for week in cells
        for cell in week
        if cell["date"] is not None
    }

    events = db.query(models.Event).filter(
        models.Event.start_time >= first_day,
        models.Event.start_time <= last_day,
    ).order_by(models.Event.start_time).all()

    for event in events:
        event_date = event.start_time.date()
        if event_date in cells_by_date:
            cells_by_date[event_date]["entries"].append(
                {
                    "type": "event",
                    "title": event.title,
                    "time": event.start_time.strftime("%H:%M"),
                    "url": f"/events/{event.id}/page",
                }
            )

    routines = db.query(models.Routine).filter(
        models.Routine.status == "active",
    ).all()

    for routine in routines:
        for reminder in routine.reminders:
            for cell_date, cell in cells_by_date.items():
                if not routine_occurs_on_date(routine, reminder, cell_date):
                    continue

                cell["entries"].append(
                    {
                        "type": "routine",
                        "title": routine.title,
                        "time": reminder.time_of_day,
                        "url": f"/routines/{routine.id}/page",
                    }
                )

    previous_month = first_day - timedelta(days=1)
    next_month = last_day + timedelta(days=1)

    return {
        "year": year,
        "month": month,
        "month_name": first_day.strftime("%B %Y"),
        "weeks": cells,
        "previous_year": previous_month.year,
        "previous_month": previous_month.month,
        "next_year": next_month.year,
        "next_month": next_month.month,
    }


def routine_occurs_on_date(routine, reminder, cell_date: date) -> bool:
    if routine.start_date and cell_date < routine.start_date.date():
        return False

    if routine.end_date and cell_date > routine.end_date.date():
        return False

    weekday = cell_date.weekday()

    if reminder.repeat_type == "daily":
        return True

    if reminder.repeat_type == "weekdays":
        return weekday < 5

    if reminder.repeat_type == "weekly":
        anchor = routine.start_date.date() if routine.start_date else date(
            cell_date.year,
            cell_date.month,
            1,
        )
        return (cell_date - anchor).days >= 0 and (cell_date - anchor).days % 7 == 0

    return False

@app.get("/routines")
def routines_page(request: Request, db: Session = Depends(get_db)):
    routines = db.query(models.Routine).order_by(models.Routine.id.desc()).all()
    return templates.TemplateResponse(
        "routines.html",
        {"request": request, "routines": routines},
    )


@app.get("/routines/new")
def new_routine_page(request: Request):
    return templates.TemplateResponse(
        "new_routine.html",
        {"request": request},
    )


@app.post("/web/routines")
async def create_routine_from_form(
    request: Request,
    db: Session = Depends(get_db),
):
    form = await request.form()
    title = form.get("title")
    description = form.get("description", "")
    category = form.get("category", "general")
    start_date = form.get("start_date", "")
    end_date = form.get("end_date", "")
    ai_enabled = form.get("ai_enabled") == "on"
    ai_instruction = form.get("ai_instruction", "")

    parsed_start_date = None
    parsed_end_date = None

    if start_date:
        parsed_start_date = datetime.fromisoformat(start_date + "T00:00:00")

    if end_date:
        parsed_end_date = datetime.fromisoformat(end_date + "T23:59:59")

    routine = models.Routine(
        title=title,
        description=description,
        category=category,
        start_date=parsed_start_date,
        end_date=parsed_end_date,
        ai_enabled=ai_enabled,
        ai_instruction=ai_instruction,
        status="active",
    )

    db.add(routine)
    db.commit()
    db.refresh(routine)

    for reminder_data in parse_routine_reminder_lists(form):
        reminder = models.RoutineReminder(
            routine_id=routine.id,
            repeat_type=reminder_data["repeat_type"],
            time_of_day=reminder_data["time_of_day"],
            message=reminder_data["message"],
            status="pending",
        )
        db.add(reminder)

    db.commit()

    return RedirectResponse(url=f"/routines/{routine.id}/page", status_code=303)


@app.get("/routines/{routine_id}/page")
def routine_detail_page(
    routine_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    routine = db.query(models.Routine).filter(models.Routine.id == routine_id).first()

    if routine is None:
        raise HTTPException(status_code=404, detail="Routine not found")

    return templates.TemplateResponse(
        "routine_detail.html",
        {"request": request, "routine": routine},
    )


@app.get("/routines/{routine_id}/edit")
def edit_routine_page(
    routine_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    routine = db.query(models.Routine).filter(models.Routine.id == routine_id).first()

    if routine is None:
        raise HTTPException(status_code=404, detail="Routine not found")

    return templates.TemplateResponse(
        "edit_routine.html",
        {"request": request, "routine": routine},
    )


@app.post("/web/routines/{routine_id}/edit")
def update_routine_from_form(
    routine_id: int,
    title: str = Form(...),
    description: str = Form(""),
    category: str = Form("general"),
    status: str = Form("active"),
    start_date: str = Form(""),
    end_date: str = Form(""),
    ai_enabled: str = Form(""),
    ai_instruction: str = Form(""),
    db: Session = Depends(get_db),
):
    routine = db.query(models.Routine).filter(models.Routine.id == routine_id).first()

    if routine is None:
        raise HTTPException(status_code=404, detail="Routine not found")

    routine.title = title
    routine.description = description
    routine.category = category
    routine.status = status
    routine.start_date = datetime.fromisoformat(start_date + "T00:00:00") if start_date else None
    routine.end_date = datetime.fromisoformat(end_date + "T23:59:59") if end_date else None
    routine.ai_enabled = ai_enabled == "on"
    routine.ai_instruction = ai_instruction

    db.commit()

    return RedirectResponse(url=f"/routines/{routine.id}/page", status_code=303)


@app.post("/web/routines/{routine_id}/delete")
def delete_routine_from_form(
    routine_id: int,
    db: Session = Depends(get_db),
):
    routine = db.query(models.Routine).filter(models.Routine.id == routine_id).first()

    if routine is None:
        raise HTTPException(status_code=404, detail="Routine not found")

    db.delete(routine)
    db.commit()

    return RedirectResponse(url="/routines", status_code=303)


@app.post("/web/routines/{routine_id}/reminders")
def add_routine_reminder_from_form(
    routine_id: int,
    repeat_type: str = Form("daily"),
    time_of_day: str = Form(...),
    message: str = Form(""),
    db: Session = Depends(get_db),
):
    routine = db.query(models.Routine).filter(models.Routine.id == routine_id).first()

    if routine is None:
        raise HTTPException(status_code=404, detail="Routine not found")

    reminder = models.RoutineReminder(
        routine_id=routine_id,
        repeat_type=repeat_type,
        time_of_day=time_of_day,
        message=message,
        status="pending",
    )

    db.add(reminder)
    db.commit()

    return RedirectResponse(url=f"/routines/{routine_id}/page", status_code=303)


@app.post("/web/notifications")
def create_notification_from_form(
    target_type: str = Form(...),
    target_id: int = Form(...),
    trigger_type: str = Form(...),
    minutes_before: int = Form(None),
    scheduled_datetime: str = Form(""),
    time_of_day: str = Form(""),
    message: str = Form(""),
    db: Session = Depends(get_db),
):
    parsed_scheduled_datetime = None

    if scheduled_datetime:
        parsed_scheduled_datetime = datetime.fromisoformat(scheduled_datetime)

    notification = models.Notification(
        target_type=target_type,
        target_id=target_id,
        trigger_type=trigger_type,
        minutes_before=minutes_before,
        scheduled_datetime=parsed_scheduled_datetime,
        time_of_day=time_of_day or None,
        message=message,
        status="active",
    )

    db.add(notification)
    db.commit()

    if target_type == "event":
        return RedirectResponse(url=f"/events/{target_id}/page", status_code=303)

    if target_type == "routine":
        return RedirectResponse(url=f"/routines/{target_id}/page", status_code=303)

    return RedirectResponse(url="/", status_code=303)

@app.post("/web/routine-reminders/{reminder_id}/delete")
def delete_routine_reminder_from_form(
    reminder_id: int,
    db: Session = Depends(get_db),
):
    reminder = db.query(models.RoutineReminder).filter(
        models.RoutineReminder.id == reminder_id
    ).first()

    if reminder is None:
        raise HTTPException(status_code=404, detail="Routine reminder not found")

    routine_id = reminder.routine_id

    db.delete(reminder)
    db.commit()

    return RedirectResponse(url=f"/routines/{routine_id}/page", status_code=303)


@app.get("/routine-reminders/{reminder_id}/edit")
def edit_routine_reminder_page(
    reminder_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    reminder = db.query(models.RoutineReminder).filter(
        models.RoutineReminder.id == reminder_id
    ).first()

    if reminder is None:
        raise HTTPException(status_code=404, detail="Routine reminder not found")

    return templates.TemplateResponse(
        "edit_routine_reminder.html",
        {"request": request, "reminder": reminder},
    )


@app.post("/web/routine-reminders/{reminder_id}/edit")
def update_routine_reminder_from_form(
    reminder_id: int,
    repeat_type: str = Form("daily"),
    time_of_day: str = Form(...),
    message: str = Form(""),
    db: Session = Depends(get_db),
):
    reminder = db.query(models.RoutineReminder).filter(
        models.RoutineReminder.id == reminder_id
    ).first()

    if reminder is None:
        raise HTTPException(status_code=404, detail="Routine reminder not found")

    reminder.repeat_type = repeat_type
    reminder.time_of_day = time_of_day
    reminder.message = message
    reminder.status = "pending"
    reminder.last_sent_at = None

    routine_id = reminder.routine_id

    db.commit()

    return RedirectResponse(url=f"/routines/{routine_id}/page", status_code=303)

@app.post("/web/events/{event_id}/reminders")
def add_reminder_from_form(
    event_id: int,
    reminder_type: str = Form("relative"),
    minutes_before: int = Form(None),
    repeat_type: str = Form("once"),
    time_of_day: str = Form(""),
    start_date: str = Form(""),
    end_date: str = Form(""),
    message: str = Form(""),
    db: Session = Depends(get_db),
):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    parsed_start_date = None
    parsed_end_date = None

    if start_date:
        parsed_start_date = datetime.fromisoformat(start_date + "T00:00:00")

    if end_date:
        parsed_end_date = datetime.fromisoformat(end_date + "T23:59:59")

    reminder = models.Reminder(
        event_id=event_id,
        reminder_type=reminder_type,
        minutes_before=minutes_before,
        repeat_type=repeat_type,
        time_of_day=time_of_day or None,
        start_date=parsed_start_date,
        end_date=parsed_end_date,
        message=message,
        status="pending",
    )

    db.add(reminder)
    db.commit()

    return RedirectResponse(url=f"/events/{event_id}/page", status_code=303)


@app.get("/reminders/{reminder_id}/edit")
def edit_reminder_page(
    reminder_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    reminder = db.query(models.Reminder).filter(
        models.Reminder.id == reminder_id
    ).first()

    if reminder is None:
        raise HTTPException(status_code=404, detail="Reminder not found")

    return templates.TemplateResponse(
        "edit_reminder.html",
        {"request": request, "reminder": reminder},
    )


@app.post("/web/reminders/{reminder_id}/edit")
def update_reminder_from_form(
    reminder_id: int,
    minutes_before: int = Form(...),
    message: str = Form(""),
    db: Session = Depends(get_db),
):
    reminder = db.query(models.Reminder).filter(
        models.Reminder.id == reminder_id
    ).first()

    if reminder is None:
        raise HTTPException(status_code=404, detail="Reminder not found")

    reminder.minutes_before = minutes_before
    reminder.message = message
    reminder.status = "pending"

    event_id = reminder.event_id

    db.commit()

    return RedirectResponse(url=f"/events/{event_id}/page", status_code=303)


@app.post("/web/reminders/{reminder_id}/delete")
def delete_reminder_from_form(
    reminder_id: int,
    db: Session = Depends(get_db),
):
    reminder = db.query(models.Reminder).filter(
        models.Reminder.id == reminder_id
    ).first()

    if reminder is None:
        raise HTTPException(status_code=404, detail="Reminder not found")

    event_id = reminder.event_id

    db.delete(reminder)
    db.commit()

    return RedirectResponse(url=f"/events/{event_id}/page", status_code=303)

@app.get("/checklist/{item_id}/edit")
def edit_checklist_page(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    item = db.query(models.ChecklistItem).filter(
        models.ChecklistItem.id == item_id
    ).first()

    if item is None:
        raise HTTPException(status_code=404, detail="Checklist item not found")

    return templates.TemplateResponse(
        "edit_checklist.html",
        {"request": request, "item": item},
    )


@app.post("/web/checklist/{item_id}/edit")
def update_checklist_from_form(
    item_id: int,
    content: str = Form(...),
    db: Session = Depends(get_db),
):
    item = db.query(models.ChecklistItem).filter(
        models.ChecklistItem.id == item_id
    ).first()

    if item is None:
        raise HTTPException(status_code=404, detail="Checklist item not found")

    item.content = content
    event_id = item.event_id

    db.commit()

    return RedirectResponse(url=f"/events/{event_id}/page", status_code=303)


@app.post("/web/checklist/{item_id}/uncheck")
def uncheck_item_from_form(
    item_id: int,
    db: Session = Depends(get_db),
):
    item = db.query(models.ChecklistItem).filter(
        models.ChecklistItem.id == item_id
    ).first()

    if item is None:
        raise HTTPException(status_code=404, detail="Checklist item not found")

    item.is_checked = False
    event_id = item.event_id

    db.commit()

    return RedirectResponse(url=f"/events/{event_id}/page", status_code=303)


@app.post("/web/checklist/{item_id}/delete")
def delete_checklist_from_form(
    item_id: int,
    db: Session = Depends(get_db),
):
    item = db.query(models.ChecklistItem).filter(
        models.ChecklistItem.id == item_id
    ).first()

    if item is None:
        raise HTTPException(status_code=404, detail="Checklist item not found")

    event_id = item.event_id

    db.delete(item)
    db.commit()

    return RedirectResponse(url=f"/events/{event_id}/page", status_code=303)

@app.get("/events/{event_id}/edit")
def edit_event_page(event_id: int, request: Request, db: Session = Depends(get_db)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    return templates.TemplateResponse(
        "edit_event.html",
        {"request": request, "event": event}
    )


@app.post("/web/events/{event_id}/edit")
def update_event_from_form(
    event_id: int,
    title: str = Form(...),
    description: str = Form(""),
    location: str = Form(""),
    event_time: str = Form(...),
    category: str = Form("general"),
    db: Session = Depends(get_db),
):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    event.title = title
    event.description = description
    event.location = location
    parsed_event_time = datetime.fromisoformat(event_time)
    event.start_time = parsed_event_time
    event.end_time = parsed_event_time
    event.category = category

    db.commit()

    return RedirectResponse(url=f"/events/{event.id}/page", status_code=303)


@app.post("/web/events/{event_id}/delete")
def delete_event_from_form(event_id: int, db: Session = Depends(get_db)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    db.delete(event)
    db.commit()

    return RedirectResponse(url="/", status_code=303)


@app.get("/events/new")
def new_event_page(request: Request):
    return templates.TemplateResponse(
        "new_event.html",
        {"request": request}
    )


@app.post("/web/events")
async def create_event_from_form(
    request: Request,
    db: Session = Depends(get_db),
):
    form = await request.form()
    title = form.get("title")
    description = form.get("description", "")
    location = form.get("location", "")
    event_time = form.get("event_time")
    category = form.get("category", "general")
    reminder_rows, checklist_items = parse_event_form_lists(form)
    parsed_event_time = datetime.fromisoformat(event_time)

    event = models.Event(
        title=title,
        description=description,
        location=location,
        start_time=parsed_event_time,
        end_time=parsed_event_time,
        category=category,
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    for reminder_data in reminder_rows:
        reminder = models.Reminder(
            event_id=event.id,
            reminder_type="relative",
            minutes_before=reminder_data["minutes_before"],
            repeat_type="once",
            message=reminder_data["message"],
            status="pending",
        )
        db.add(reminder)

    for content in checklist_items:
        item = models.ChecklistItem(
            event_id=event.id,
            content=content,
        )
        db.add(item)

    db.commit()

    return RedirectResponse(url=f"/events/{event.id}/page", status_code=303)


@app.get("/events/{event_id}/page")
def event_detail_page(event_id: int, request: Request, db: Session = Depends(get_db)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    return templates.TemplateResponse(
        "event_detail.html",
        {"request": request, "event": event}
    )


@app.post("/web/events/{event_id}/checklist")
def add_checklist_from_form(
    event_id: int,
    content: str = Form(...),
    db: Session = Depends(get_db),
):
    item = models.ChecklistItem(
        event_id=event_id,
        content=content,
    )

    db.add(item)
    db.commit()

    return RedirectResponse(url=f"/events/{event_id}/page", status_code=303)


@app.post("/web/checklist/{item_id}/check")
def check_item_from_form(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.ChecklistItem).filter(
        models.ChecklistItem.id == item_id
    ).first()

    if item is None:
        raise HTTPException(status_code=404, detail="Checklist item not found")

    item.is_checked = True
    event_id = item.event_id

    db.commit()

    return RedirectResponse(url=f"/events/{event_id}/page", status_code=303)

@app.post("/events", response_model=schemas.EventOut)
def create_event(event_data: schemas.EventCreate, db: Session = Depends(get_db)):
    event = models.Event(
        title=event_data.title,
        description=event_data.description,
        location=event_data.location,
        start_time=event_data.start_time,
        end_time=event_data.end_time,
        category=event_data.category,
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    for reminder_data in event_data.reminders:
        reminder = models.Reminder(
            event_id=event.id,
            minutes_before=reminder_data.minutes_before,
            message=reminder_data.message,
        )
        db.add(reminder)

    db.commit()
    db.refresh(event)

    return event

@app.get("/reminders/due", response_model=List[schemas.DueReminderOut])
def list_due_reminders(db: Session = Depends(get_db)):
    now = datetime.now()

    reminders = db.query(models.Reminder).join(models.Event).filter(
        models.Event.status == "pending",
        models.Reminder.status == "pending",
    ).all()

    due_reminders = []

    for reminder in reminders:
        reminder_time = reminder.event.start_time - timedelta(
            minutes=reminder.minutes_before
        )

        if reminder_time <= now:
            due_reminders.append(
                schemas.DueReminderOut(
                    reminder_id=reminder.id,
                    event_id=reminder.event.id,
                    event_title=reminder.event.title,
                    event_start_time=reminder.event.start_time,
                    minutes_before=reminder.minutes_before,
                    message=reminder.message,
                    reminder_time=reminder_time,
                )
            )

    return due_reminders


@app.patch("/reminders/{reminder_id}/send")
def mark_reminder_as_sent(reminder_id: int, db: Session = Depends(get_db)):
    reminder = db.query(models.Reminder).filter(
        models.Reminder.id == reminder_id
    ).first()

    if reminder is None:
        raise HTTPException(status_code=404, detail="Reminder not found")

    if reminder.event.status == "completed":
        reminder.status = "cancelled"
    else:
        reminder.status = "sent"

    db.commit()

    return {
        "message": "Reminder status updated",
        "reminder_id": reminder.id,
        "status": reminder.status,
    }

@app.get("/events", response_model=List[schemas.EventOut])
def list_events(db: Session = Depends(get_db)):
    return db.query(models.Event).all()


@app.get("/events/{event_id}", response_model=schemas.EventOut)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    return event


@app.patch("/events/{event_id}/complete", response_model=schemas.EventOut)
def complete_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    event.status = "completed"

    for reminder in event.reminders:
        if reminder.status == "pending":
            reminder.status = "cancelled"

    db.commit()
    db.refresh(event)

    return event


@app.delete("/events/{event_id}")
def delete_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    db.delete(event)
    db.commit()

    return {"message": "Event deleted"}


@app.post("/events/{event_id}/checklist", response_model=schemas.ChecklistItemOut)
def add_checklist_item(
    event_id: int,
    item_data: schemas.ChecklistItemCreate,
    db: Session = Depends(get_db),
):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()

    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    item = models.ChecklistItem(
        event_id=event_id,
        content=item_data.content,
    )

    db.add(item)
    db.commit()
    db.refresh(item)

    return item


@app.get("/events/{event_id}/checklist", response_model=List[schemas.ChecklistItemOut])
def list_checklist_items(event_id: int, db: Session = Depends(get_db)):
    return db.query(models.ChecklistItem).filter(
        models.ChecklistItem.event_id == event_id
    ).all()


@app.patch("/checklist/{item_id}/check", response_model=schemas.ChecklistItemOut)
def check_checklist_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.ChecklistItem).filter(
        models.ChecklistItem.id == item_id
    ).first()

    if item is None:
        raise HTTPException(status_code=404, detail="Checklist item not found")

    item.is_checked = True
    db.commit()
    db.refresh(item)

    return item
