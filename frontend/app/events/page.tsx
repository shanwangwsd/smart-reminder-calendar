"use client";

import { FormEvent, useEffect, useState } from "react";
import { api, EventItem } from "../../lib/api";

export default function EventsPage() {
  const [events, setEvents] = useState<EventItem[]>([]);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [reminderRows, setReminderRows] = useState([0]);
  const [checklistRows, setChecklistRows] = useState([0]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadEvents() {
    setLoading(true);
    setError("");
    try {
      setEvents(await api.events());
    } catch (error) {
      setError(error instanceof Error ? error.message : "Failed to load events");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadEvents();
  }, []);

  async function createEvent(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const title = String(form.get("title") ?? "");
    const eventTime = String(form.get("event_time") ?? "");
    const reminderMinutes = form.getAll("reminder_minutes");
    const reminderMessages = form.getAll("reminder_message");
    const checklistItems = form
      .getAll("checklist_item")
      .map((value) => String(value).trim())
      .filter(Boolean);

    await api.createEvent({
      title,
      description: String(form.get("description") ?? ""),
      location: String(form.get("location") ?? ""),
      event_time: eventTime,
      category: String(form.get("category") ?? "general"),
      reminders: reminderMinutes
        .map((value, index) => ({
          minutes_before: Number(value),
          message: String(reminderMessages[index] ?? ""),
        }))
        .filter((reminder) => Number.isFinite(reminder.minutes_before)),
      checklist_items: checklistItems.map((content) => ({ content })),
    });

    event.currentTarget.reset();
    setReminderRows([Date.now()]);
    setChecklistRows([Date.now() + 1]);
    await loadEvents();
  }

  async function updateEvent(event: FormEvent<HTMLFormElement>, id: number) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await api.updateEvent(id, {
      title: String(form.get("title") ?? ""),
      description: String(form.get("description") ?? ""),
      location: String(form.get("location") ?? ""),
      event_time: String(form.get("event_time") ?? ""),
      category: String(form.get("category") ?? "general"),
      status: String(form.get("status") ?? "pending"),
    });
    setEditingId(null);
    await loadEvents();
  }

  async function deleteEvent(id: number) {
    if (!confirm("Delete this event?")) return;
    await api.deleteEvent(id);
    await loadEvents();
  }

  return (
    <main className="page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Events</h1>
          <p className="page-subtitle">One-time reminders with checklist support.</p>
        </div>
      </div>

      <form className="panel" onSubmit={createEvent}>
        <h2>Create Event</h2>
        <div className="form-grid">
          <p>
            <label>Title</label>
            <input name="title" required />
          </p>
          <p>
            <label>Event Time</label>
            <input name="event_time" type="datetime-local" required />
          </p>
          <p>
            <label>Location</label>
            <input name="location" />
          </p>
          <p>
            <label>Category</label>
            <input name="category" defaultValue="study" />
          </p>
          <p className="full">
            <label>Description</label>
            <textarea name="description" />
          </p>
          <div className="full repeat-block">
            <div className="section-row">
              <h3>Reminders</h3>
              <button
                className="secondary"
                type="button"
                onClick={() => setReminderRows((rows) => [...rows, Date.now()])}
              >
                Add Reminder
              </button>
            </div>
            {reminderRows.map((row, index) => (
              <div className="inline-grid" key={row}>
                <p>
                  <label>Minutes Before</label>
                  <input name="reminder_minutes" type="number" defaultValue={index === 0 ? 10 : 0} min={0} />
                </p>
                <p>
                  <label>Message</label>
                  <input name="reminder_message" placeholder="Email reminder text" />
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
          <div className="full repeat-block">
            <div className="section-row">
              <h3>Checklist</h3>
              <button
                className="secondary"
                type="button"
                onClick={() => setChecklistRows((rows) => [...rows, Date.now()])}
              >
                Add Item
              </button>
            </div>
            {checklistRows.map((row) => (
              <div className="inline-grid two" key={row}>
                <p>
                  <label>Item</label>
                  <input name="checklist_item" placeholder="Laptop, notes, files..." />
                </p>
                <button
                  className="danger compact"
                  type="button"
                  onClick={() => setChecklistRows((rows) => rows.filter((item) => item !== row))}
                  disabled={checklistRows.length === 1}
                >
                  Remove
                </button>
              </div>
            ))}
          </div>
        </div>
        <div className="actions">
          <button className="primary" type="submit">Create Event</button>
        </div>
      </form>

      {error && <div className="empty-state">{error}</div>}
      {loading && <div className="empty-state">Loading events...</div>}

      <div className="grid">
        {events.map((item) => (
          <article className="card" key={item.id}>
            {editingId === item.id ? (
              <form onSubmit={(event) => updateEvent(event, item.id)}>
                <div className="form-grid">
                  <p>
                    <label>Title</label>
                    <input name="title" defaultValue={item.title} required />
                  </p>
                  <p>
                    <label>Event Time</label>
                    <input name="event_time" type="datetime-local" defaultValue={item.event_time.slice(0, 16)} required />
                  </p>
                  <p>
                    <label>Location</label>
                    <input name="location" defaultValue={item.location ?? ""} />
                  </p>
                  <p>
                    <label>Category</label>
                    <input name="category" defaultValue={item.category} />
                  </p>
                  <p>
                    <label>Status</label>
                    <select name="status" defaultValue={item.status}>
                      <option value="pending">Pending</option>
                      <option value="completed">Completed</option>
                      <option value="cancelled">Cancelled</option>
                    </select>
                  </p>
                  <p className="full">
                    <label>Description</label>
                    <textarea name="description" defaultValue={item.description ?? ""} />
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
                  <span>{new Date(item.event_time).toLocaleString()}</span>
                  <span>{item.location || "No location"}</span>
                  <span>{item.category}</span>
                </div>
                <p>{item.description || "No description."}</p>
                <div className="meta">
                  <span>{item.reminders.length} reminders</span>
                  <span>{item.checklist_items.length} checklist items</span>
                </div>
                <div className="actions">
                  <button className="secondary" type="button" onClick={() => setEditingId(item.id)}>
                    Edit
                  </button>
                  <button className="danger" type="button" onClick={() => deleteEvent(item.id)}>
                    Delete
                  </button>
                </div>
              </>
            )}
          </article>
        ))}
        {!loading && events.length === 0 && <div className="empty-state">No events yet.</div>}
      </div>
    </main>
  );
}
