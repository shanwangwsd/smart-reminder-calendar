"use client";

import { useEffect, useState } from "react";
import { api, CalendarResponse } from "../lib/api";

export default function CalendarPage() {
  const [calendar, setCalendar] = useState<CalendarResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadCalendar(year?: number, month?: number) {
    setLoading(true);
    setError("");
    try {
      setCalendar(await api.calendar(year, month));
    } catch (error) {
      setError(error instanceof Error ? error.message : "Failed to load calendar");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadCalendar();
  }, []);

  return (
    <main className="page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Calendar</h1>
          <p className="page-subtitle">Events and routines in one month view.</p>
        </div>
      </div>

      {error && <div className="empty-state">{error}</div>}
      {loading && <div className="empty-state">Loading calendar...</div>}

      {calendar && (
        <>
          <div className="calendar-header">
            <button
              className="secondary"
              type="button"
              onClick={() => loadCalendar(calendar.previous_year, calendar.previous_month)}
            >
              Previous
            </button>
            <h2>{calendar.month_name}</h2>
            <button
              className="secondary"
              type="button"
              onClick={() => loadCalendar(calendar.next_year, calendar.next_month)}
            >
              Next
            </button>
          </div>

          <div className="calendar">
            {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((day) => (
              <div className="weekday" key={day}>
                {day}
              </div>
            ))}

            {calendar.weeks.flat().map((cell, index) => (
              <div className="day" key={`${cell.date ?? "blank"}-${index}`}>
                {cell.day ? <div className="day-number">{cell.day}</div> : null}
                {cell.entries.map((entry, entryIndex) => (
                  <div
                    className={`calendar-item ${entry.type}`}
                    key={`${entry.title}-${entry.time}-${entryIndex}`}
                  >
                    {entry.time} {entry.title}
                  </div>
                ))}
              </div>
            ))}
          </div>
        </>
      )}
    </main>
  );
}
