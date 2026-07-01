export type CalendarEntry = {
  type: "event" | "routine";
  title: string;
  time: string;
  url: string;
};

export type CalendarCell = {
  day: number;
  date: string | null;
  entries: CalendarEntry[];
};

export type CalendarResponse = {
  year: number;
  month: number;
  month_name: string;
  weeks: CalendarCell[][];
  previous_year: number;
  previous_month: number;
  next_year: number;
  next_month: number;
};

export type EventReminder = {
  id: number;
  minutes_before: number;
  message: string | null;
  status: string;
};

export type ChecklistItem = {
  id: number;
  content: string;
  is_checked: boolean;
};

export type EventItem = {
  id: number;
  title: string;
  description: string | null;
  location: string | null;
  event_time: string;
  category: string;
  status: string;
  reminders: EventReminder[];
  checklist_items: ChecklistItem[];
};

export type RoutineReminder = {
  id: number;
  repeat_type: string;
  time_of_day: string;
  message: string | null;
  status: string;
};

export type RoutineItem = {
  id: number;
  title: string;
  description: string | null;
  category: string;
  status: string;
  start_date: string | null;
  end_date: string | null;
  ai_enabled: boolean;
  ai_instruction: string | null;
  reminders: RoutineReminder[];
};

export type Settings = {
  id: number | null;
  name: string;
  gmail_address: string;
  has_gmail_app_password: boolean;
  ai_provider: "openai" | "gemini";
  openai_model: string;
  gemini_model: string;
  has_openai_api_key: boolean;
  has_gemini_api_key: boolean;
};
