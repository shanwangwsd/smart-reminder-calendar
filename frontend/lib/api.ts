import { demoStore } from "./demoStore";
import type {
  CalendarResponse,
  EventItem,
  RoutineItem,
  Settings,
} from "./types";

export type {
  CalendarCell,
  CalendarEntry,
  CalendarResponse,
  ChecklistItem,
  EventItem,
  EventReminder,
  RoutineItem,
  RoutineReminder,
  Settings,
} from "./types";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8001";

const DEMO_MODE = process.env.NEXT_PUBLIC_DEMO_MODE === "true";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

async function requestWithDemo<T>(
  path: string,
  init: RequestInit | undefined,
  fallback: () => Promise<T>,
): Promise<T> {
  if (DEMO_MODE) return fallback();

  try {
    return await request<T>(path, init);
  } catch (error) {
    if (typeof window !== "undefined") {
      console.info("Using local demo data because the API is unavailable.", error);
      return fallback();
    }
    throw error;
  }
}

export const api = {
  calendar: (year?: number, month?: number) => {
    const params = new URLSearchParams();
    if (year) params.set("year", String(year));
    if (month) params.set("month", String(month));
    const suffix = params.toString() ? `?${params.toString()}` : "";
    return requestWithDemo<CalendarResponse>(
      `/api/calendar${suffix}`,
      undefined,
      () => demoStore.calendar(year, month),
    );
  },
  events: () =>
    requestWithDemo<EventItem[]>("/api/events", undefined, () => demoStore.events()),
  createEvent: (payload: unknown) =>
    requestWithDemo<EventItem>(
      "/api/events",
      {
        method: "POST",
        body: JSON.stringify(payload),
      },
      () => demoStore.createEvent(payload),
    ),
  updateEvent: (id: number, payload: unknown) =>
    requestWithDemo<EventItem>(
      `/api/events/${id}`,
      {
        method: "PUT",
        body: JSON.stringify(payload),
      },
      () => demoStore.updateEvent(id, payload),
    ),
  deleteEvent: (id: number) =>
    requestWithDemo<{ deleted: boolean }>(
      `/api/events/${id}`,
      { method: "DELETE" },
      () => demoStore.deleteEvent(id),
    ),
  routines: () =>
    requestWithDemo<RoutineItem[]>("/api/routines", undefined, () => demoStore.routines()),
  createRoutine: (payload: unknown) =>
    requestWithDemo<RoutineItem>(
      "/api/routines",
      {
        method: "POST",
        body: JSON.stringify(payload),
      },
      () => demoStore.createRoutine(payload),
    ),
  updateRoutine: (id: number, payload: unknown) =>
    requestWithDemo<RoutineItem>(
      `/api/routines/${id}`,
      {
        method: "PUT",
        body: JSON.stringify(payload),
      },
      () => demoStore.updateRoutine(id, payload),
    ),
  deleteRoutine: (id: number) =>
    requestWithDemo<{ deleted: boolean }>(
      `/api/routines/${id}`,
      { method: "DELETE" },
      () => demoStore.deleteRoutine(id),
    ),
  settings: () =>
    requestWithDemo<Settings>("/api/settings", undefined, () => demoStore.settings()),
  updateSettings: (payload: unknown) =>
    requestWithDemo<Settings>(
      "/api/settings",
      {
        method: "PUT",
        body: JSON.stringify(payload),
      },
      () => demoStore.updateSettings(payload),
    ),
};
