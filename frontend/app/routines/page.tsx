"use client";

import { FormEvent, useEffect, useState } from "react";
import { api, RoutineItem } from "../../lib/api";

function dateToDateTime(value: FormDataEntryValue | null, endOfDay = false) {
  const raw = String(value ?? "").trim();
  if (!raw) return null;
  return `${raw}T${endOfDay ? "23:59:59" : "00:00:00"}`;
}

export default function RoutinesPage() {
  const [routines, setRoutines] = useState<RoutineItem[]>([]);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [reminderRows, setReminderRows] = useState([0]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadRoutines() {
    setLoading(true);
    setError("");
    try {
      setRoutines(await api.routines());
    } catch (error) {
      setError(error instanceof Error ? error.message : "Failed to load routines");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadRoutines();
  }, []);

  async function createRoutine(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const repeatTypes = form.getAll("repeat_type");
    const times = form.getAll("time_of_day");
    const messages = form.getAll("message");

    await api.createRoutine({
      title: String(form.get("title") ?? ""),
      description: String(form.get("description") ?? ""),
      category: String(form.get("category") ?? "general"),
      start_date: dateToDateTime(form.get("start_date")),
      end_date: dateToDateTime(form.get("end_date"), true),
      ai_enabled: form.get("ai_enabled") === "on",
      ai_instruction: String(form.get("ai_instruction") ?? ""),
      reminders: times
        .map((time, index) => ({
          repeat_type: String(repeatTypes[index] ?? "daily"),
          time_of_day: String(time),
          message: String(messages[index] ?? ""),
        }))
        .filter((reminder) => reminder.time_of_day),
    });

    event.currentTarget.reset();
    setReminderRows([Date.now()]);
    await loadRoutines();
  }

  async function updateRoutine(event: FormEvent<HTMLFormElement>, id: number) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await api.updateRoutine(id, {
      title: String(form.get("title") ?? ""),
      description: String(form.get("description") ?? ""),
      category: String(form.get("category") ?? "general"),
      status: String(form.get("status") ?? "active"),
      start_date: dateToDateTime(form.get("start_date")),
      end_date: dateToDateTime(form.get("end_date"), true),
      ai_enabled: form.get("ai_enabled") === "on",
      ai_instruction: String(form.get("ai_instruction") ?? ""),
    });
    setEditingId(null);
    await loadRoutines();
  }

  async function deleteRoutine(id: number) {
    if (!confirm("Delete this routine?")) return;
    await api.deleteRoutine(id);
    await loadRoutines();
  }

  return (
    <main className="page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Routines</h1>
          <p className="page-subtitle">Recurring reminders with optional AI-generated email content.</p>
        </div>
      </div>

      <form className="panel" onSubmit={createRoutine}>
        <h2>Create Routine</h2>
        <div className="form-grid">
          <p>
            <label>Title</label>
            <input name="title" required />
          </p>
          <p>
            <label>Category</label>
            <input name="category" defaultValue="study" />
          </p>
          <p>
            <label>Start Date</label>
            <input name="start_date" type="date" />
          </p>
          <p>
            <label>End Date</label>
            <input name="end_date" type="date" />
          </p>
          <p className="full">
            <label>Description</label>
            <textarea name="description" />
          </p>
          <div className="full repeat-block">
            <div className="section-row">
              <h3>Reminder Times</h3>
              <button
                className="secondary"
                type="button"
                onClick={() => setReminderRows((rows) => [...rows, Date.now()])}
              >
                Add Time
              </button>
            </div>
            {reminderRows.map((row) => (
              <div className="inline-grid" key={row}>
                <p>
                  <label>Repeat Type</label>
                  <select name="repeat_type" defaultValue="daily">
                    <option value="daily">Daily</option>
                    <option value="weekdays">Weekdays</option>
                    <option value="weekly">Weekly</option>
                  </select>
                </p>
                <p>
                  <label>Time of Day</label>
                  <input name="time_of_day" type="time" required />
                </p>
                <p>
                  <label>Message</label>
                  <input name="message" placeholder="Reminder context only" />
                </p>
                <button
                  className="danger compact"
                  type="button"
                  onClick={() => setReminderRows((rows) => rows.filter((item) => item !== row))}
                  disabled={reminderRows.length === 1}
                >
                  Remove
                </button>
              </div>
            ))}
          </div>
          <p className="full">
            <label>
              <input name="ai_enabled" type="checkbox" style={{ width: "auto", marginRight: 8 }} />
              Use AI generated content
            </label>
          </p>
          <p className="full">
            <label>AI Instruction</label>
            <textarea name="ai_instruction" placeholder="根据这个 routine 生成一句温柔但坚定的中文提醒，不超过40字。" />
          </p>
        </div>
        <div className="actions">
          <button className="primary" type="submit">Create Routine</button>
        </div>
      </form>

      {error && <div className="empty-state">{error}</div>}
      {loading && <div className="empty-state">Loading routines...</div>}

      <div className="grid">
        {routines.map((item) => (
          <article className="card" key={item.id}>
            {editingId === item.id ? (
              <form onSubmit={(event) => updateRoutine(event, item.id)}>
                <div className="form-grid">
                  <p>
                    <label>Title</label>
                    <input name="title" defaultValue={item.title} required />
                  </p>
                  <p>
                    <label>Category</label>
                    <input name="category" defaultValue={item.category} />
                  </p>
                  <p>
                    <label>Start Date</label>
                    <input name="start_date" type="date" defaultValue={item.start_date ?? ""} />
                  </p>
                  <p>
                    <label>End Date</label>
                    <input name="end_date" type="date" defaultValue={item.end_date ?? ""} />
                  </p>
                  <p>
                    <label>Status</label>
                    <select name="status" defaultValue={item.status}>
                      <option value="active">Active</option>
                      <option value="paused">Paused</option>
                      <option value="completed">Completed</option>
                    </select>
                  </p>
                  <p className="full">
                    <label>Description</label>
                    <textarea name="description" defaultValue={item.description ?? ""} />
                  </p>
                  <p className="full">
                    <label>
                      <input name="ai_enabled" type="checkbox" defaultChecked={item.ai_enabled} style={{ width: "auto", marginRight: 8 }} />
                      Use AI generated content
                    </label>
                  </p>
                  <p className="full">
                    <label>AI Instruction</label>
                    <textarea name="ai_instruction" defaultValue={item.ai_instruction ?? ""} />
                  </p>
                </div>
                <div className="actions">
                  <button className="primary" type="submit">Save</button>
                  <button className="secondary" type="button" onClick={() => setEditingId(null)}>Cancel</button>
                </div>
              </form>
            ) : (
              <>
                <div className="page-header" style={{ marginBottom: 8 }}>
                  <h2>{item.title}</h2>
                  <span className="badge">{item.status}</span>
                </div>
                <div className="meta">
                  <span>{item.category}</span>
                  <span>{item.start_date ?? "Any start"}</span>
                  <span>{item.end_date ?? "No end"}</span>
                  {item.ai_enabled && <span className="badge">AI enabled</span>}
                </div>
                <p>{item.description || "No description."}</p>
                <div className="meta">
                  {item.reminders.map((reminder) => (
                    <span key={reminder.id}>
                      {reminder.repeat_type} at {reminder.time_of_day}
                    </span>
                  ))}
                </div>
                <div className="actions">
                  <button className="secondary" type="button" onClick={() => setEditingId(item.id)}>
                    Edit
                  </button>
                  <button className="danger" type="button" onClick={() => deleteRoutine(item.id)}>
                    Delete
                  </button>
                </div>
              </>
            )}
          </article>
        ))}
        {!loading && routines.length === 0 && <div className="empty-state">No routines yet.</div>}
      </div>
    </main>
  );
}
