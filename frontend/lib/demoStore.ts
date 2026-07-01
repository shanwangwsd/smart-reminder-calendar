import type {
  CalendarEntry,
  CalendarResponse,
  EventItem,
  RoutineItem,
  Settings,
} from "./types";

type EventPayload = {
  title?: string;
  description?: string | null;
  location?: string | null;
  event_time?: string;
  category?: string;
  status?: string;
  reminders?: Array<{ minutes_before?: number; message?: string | null }>;
  checklist_items?: Array<{ content?: string }>;
};

type RoutinePayload = {
  title?: string;
  description?: string | null;
  category?: string;
  status?: string;
  start_date?: string | null;
  end_date?: string | null;
  ai_enabled?: boolean;
  ai_instruction?: string | null;
  reminders?: Array<{ repeat_type?: string; time_of_day?: string; message?: string | null }>;
};

type SettingsPayload = Partial<
  Settings & {
    gmail_app_password: string;
    openai_api_key: string;
    gemini_api_key: string;
  }
>;

type DemoState = {
  events: EventItem[];
  routines: RoutineItem[];
  settings: Settings;
};

const STORAGE_KEY = "smart-reminder-calendar-demo-v1";

const defaultSettings: Settings = {
  id: 1,
  name: "Demo User",
  gmail_address: "demo@example.com",
  has_gmail_app_password: false,
  ai_provider: "gemini",
  openai_model: "gpt-4.1-mini",
  gemini_model: "gemini-3.5-flash",
  has_openai_api_key: false,
  has_gemini_api_key: false,
};

function todayAt(hour: number, minute: number) {
  const date = new Date();
  date.setHours(hour, minute, 0, 0);
  return toLocalDateTime(date);
}

function toLocalDateTime(date: Date) {
  const offsetMs = date.getTimezoneOffset() * 60_000;
  return new Date(date.getTime() - offsetMs).toISOString().slice(0, 19);
}

function toDateOnly(value: string | null | undefined) {
  if (!value) return null;
  return value.slice(0, 10);
}

function initialState(): DemoState {
  const now = new Date();
  const start = new Date(now);
  const end = new Date(now);
  end.setDate(end.getDate() + 21);

  return {
    settings: defaultSettings,
    events: [
      {
        id: 1,
        title: "Portfolio review",
        description: "Prepare project notes and update GitHub README.",
        location: "Online",
        event_time: todayAt(15, 30),
        category: "career",
        status: "pending",
        reminders: [
          { id: 1, minutes_before: 30, message: "Review project talking points.", status: "pending" },
          { id: 2, minutes_before: 5, message: "Open the meeting link.", status: "pending" },
        ],
        checklist_items: [
          { id: 1, content: "Check demo flow", is_checked: false },
          { id: 2, content: "Prepare resume bullet", is_checked: false },
        ],
      },
    ],
    routines: [
      {
        id: 1,
        title: "Vocabulary practice",
        description: "Daily focused study routine with AI-personalized email copy.",
        category: "study",
        status: "active",
        start_date: toDateOnly(toLocalDateTime(start)),
        end_date: toDateOnly(toLocalDateTime(end)),
        ai_enabled: true,
        ai_instruction: "Generate a concise Chinese motivational sentence for today's vocabulary session.",
        reminders: [
          {
            id: 1,
            repeat_type: "daily",
            time_of_day: "12:00",
            message: "Study session context for the AI prompt.",
            status: "pending",
          },
        ],
      },
      {
        id: 2,
        title: "Workday planning",
        description: "Plan tasks before deep work starts.",
        category: "work",
        status: "active",
        start_date: toDateOnly(toLocalDateTime(start)),
        end_date: null,
        ai_enabled: false,
        ai_instruction: "",
        reminders: [
          {
            id: 2,
            repeat_type: "weekdays",
            time_of_day: "09:15",
            message: "Review today's priorities.",
            status: "pending",
          },
        ],
      },
    ],
  };
}

function clone<T>(value: T): T {
  return JSON.parse(JSON.stringify(value)) as T;
}

function loadState(): DemoState {
  if (typeof window === "undefined") return initialState();

  const raw = window.localStorage.getItem(STORAGE_KEY);
  if (!raw) {
    const state = initialState();
    saveState(state);
    return state;
  }

  try {
    return JSON.parse(raw) as DemoState;
  } catch {
    const state = initialState();
    saveState(state);
    return state;
  }
}

function saveState(state: DemoState) {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function nextId(items: Array<{ id: number }>) {
  return items.reduce((max, item) => Math.max(max, item.id), 0) + 1;
}

function normalizeEventPayload(payload: EventPayload, id: number): EventItem {
  return {
    id,
    title: payload.title?.trim() || "Untitled event",
    description: payload.description || null,
    location: payload.location || null,
    event_time: payload.event_time || todayAt(10, 0),
    category: payload.category || "general",
    status: payload.status || "pending",
    reminders: (payload.reminders ?? []).map((reminder, index) => ({
      id: index + 1,
      minutes_before: Number(reminder.minutes_before ?? 10),
      message: reminder.message ?? "",
      status: "pending",
    })),
    checklist_items: (payload.checklist_items ?? []).map((item, index) => ({
      id: index + 1,
      content: item.content?.trim() || "Checklist item",
      is_checked: false,
    })),
  };
}

function normalizeRoutinePayload(payload: RoutinePayload, id: number): RoutineItem {
  return {
    id,
    title: payload.title?.trim() || "Untitled routine",
    description: payload.description || null,
    category: payload.category || "general",
    status: payload.status || "active",
    start_date: toDateOnly(payload.start_date),
    end_date: toDateOnly(payload.end_date),
    ai_enabled: Boolean(payload.ai_enabled),
    ai_instruction: payload.ai_instruction || "",
    reminders: (payload.reminders ?? []).map((reminder, index) => ({
      id: index + 1,
      repeat_type: reminder.repeat_type || "daily",
      time_of_day: reminder.time_of_day || "09:00",
      message: reminder.message ?? "",
      status: "pending",
    })),
  };
}

function eventEntriesForDate(events: EventItem[], dateKey: string): CalendarEntry[] {
  return events
    .filter((event) => event.event_time.slice(0, 10) === dateKey)
    .map((event) => ({
      type: "event" as const,
      title: event.title,
      time: event.event_time.slice(11, 16),
      url: `/events/${event.id}`,
    }));
}

function routineApplies(routine: RoutineItem, reminderRepeatType: string, date: Date, dateKey: string) {
  if (routine.status !== "active") return false;
  if (routine.start_date && dateKey < routine.start_date) return false;
  if (routine.end_date && dateKey > routine.end_date) return false;

  const day = date.getDay();
  if (reminderRepeatType === "weekdays") return day >= 1 && day <= 5;
  if (reminderRepeatType === "weekly") return day === 1;
  return true;
}

function routineEntriesForDate(routines: RoutineItem[], date: Date, dateKey: string): CalendarEntry[] {
  return routines.flatMap((routine) =>
    routine.reminders
      .filter((reminder) => routineApplies(routine, reminder.repeat_type, date, dateKey))
      .map((reminder) => ({
        type: "routine" as const,
        title: routine.title,
        time: reminder.time_of_day.slice(0, 5),
        url: `/routines/${routine.id}`,
      })),
  );
}

function buildCalendar(state: DemoState, year?: number, month?: number): CalendarResponse {
  const today = new Date();
  const calendarYear = year ?? today.getFullYear();
  const calendarMonth = month ?? today.getMonth() + 1;
  const firstOfMonth = new Date(calendarYear, calendarMonth - 1, 1);
  const daysInMonth = new Date(calendarYear, calendarMonth, 0).getDate();
  const mondayOffset = (firstOfMonth.getDay() + 6) % 7;
  const cells = [];

  for (let index = 0; index < mondayOffset; index += 1) {
    cells.push({ day: 0, date: null, entries: [] });
  }

  for (let day = 1; day <= daysInMonth; day += 1) {
    const date = new Date(calendarYear, calendarMonth - 1, day);
    const dateKey = toLocalDateTime(date).slice(0, 10);
    const entries = [
      ...eventEntriesForDate(state.events, dateKey),
      ...routineEntriesForDate(state.routines, date, dateKey),
    ].sort((a, b) => a.time.localeCompare(b.time));

    cells.push({ day, date: dateKey, entries });
  }

  while (cells.length % 7 !== 0) {
    cells.push({ day: 0, date: null, entries: [] });
  }

  const weeks = [];
  for (let index = 0; index < cells.length; index += 7) {
    weeks.push(cells.slice(index, index + 7));
  }

  const previousDate = new Date(calendarYear, calendarMonth - 2, 1);
  const nextDate = new Date(calendarYear, calendarMonth, 1);

  return {
    year: calendarYear,
    month: calendarMonth,
    month_name: firstOfMonth.toLocaleDateString("en", { month: "long", year: "numeric" }),
    weeks,
    previous_year: previousDate.getFullYear(),
    previous_month: previousDate.getMonth() + 1,
    next_year: nextDate.getFullYear(),
    next_month: nextDate.getMonth() + 1,
  };
}

export const demoStore = {
  calendar(year?: number, month?: number) {
    return Promise.resolve(buildCalendar(loadState(), year, month));
  },
  events() {
    return Promise.resolve(clone(loadState().events));
  },
  createEvent(payload: unknown) {
    const state = loadState();
    const event = normalizeEventPayload(payload as EventPayload, nextId(state.events));
    state.events.push(event);
    saveState(state);
    return Promise.resolve(clone(event));
  },
  updateEvent(id: number, payload: unknown) {
    const state = loadState();
    const index = state.events.findIndex((event) => event.id === id);
    if (index === -1) throw new Error("Demo event not found");

    const current = state.events[index];
    state.events[index] = {
      ...current,
      ...normalizeEventPayload({ ...current, ...(payload as EventPayload) }, id),
      reminders: current.reminders,
      checklist_items: current.checklist_items,
    };
    saveState(state);
    return Promise.resolve(clone(state.events[index]));
  },
  deleteEvent(id: number) {
    const state = loadState();
    state.events = state.events.filter((event) => event.id !== id);
    saveState(state);
    return Promise.resolve({ deleted: true });
  },
  routines() {
    return Promise.resolve(clone(loadState().routines));
  },
  createRoutine(payload: unknown) {
    const state = loadState();
    const routine = normalizeRoutinePayload(payload as RoutinePayload, nextId(state.routines));
    state.routines.push(routine);
    saveState(state);
    return Promise.resolve(clone(routine));
  },
  updateRoutine(id: number, payload: unknown) {
    const state = loadState();
    const index = state.routines.findIndex((routine) => routine.id === id);
    if (index === -1) throw new Error("Demo routine not found");

    const current = state.routines[index];
    state.routines[index] = {
      ...current,
      ...normalizeRoutinePayload({ ...current, ...(payload as RoutinePayload) }, id),
      reminders: current.reminders,
    };
    saveState(state);
    return Promise.resolve(clone(state.routines[index]));
  },
  deleteRoutine(id: number) {
    const state = loadState();
    state.routines = state.routines.filter((routine) => routine.id !== id);
    saveState(state);
    return Promise.resolve({ deleted: true });
  },
  settings() {
    return Promise.resolve(clone(loadState().settings));
  },
  updateSettings(payload: unknown) {
    const state = loadState();
    const data = payload as SettingsPayload;
    state.settings = {
      ...state.settings,
      name: data.name ?? state.settings.name,
      gmail_address: data.gmail_address ?? state.settings.gmail_address,
      ai_provider: data.ai_provider ?? state.settings.ai_provider,
      openai_model: data.openai_model ?? state.settings.openai_model,
      gemini_model: data.gemini_model ?? state.settings.gemini_model,
      has_gmail_app_password:
        Boolean(data.gmail_app_password) || state.settings.has_gmail_app_password,
      has_openai_api_key: Boolean(data.openai_api_key) || state.settings.has_openai_api_key,
      has_gemini_api_key: Boolean(data.gemini_api_key) || state.settings.has_gemini_api_key,
    };
    saveState(state);
    return Promise.resolve(clone(state.settings));
  },
};
