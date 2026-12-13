import { useState } from "react";

const EMPTY = { code: "", name: "", venue: "", category: "", starts_at: "", price: "", seats_available: "" };

const FIELDS = [
  ["code", "Event code", { type: "text" }],
  ["name", "Name", { type: "text" }],
  ["venue", "Venue", { type: "text" }],
  ["category", "Category", { type: "text", placeholder: "concert, sports…" }],
  ["starts_at", "Date and time", { type: "datetime-local" }],
  ["price", "Ticket price (₹)", { type: "number", min: 0, step: "0.01" }],
  ["seats_available", "Seats available", { type: "number", min: 0, step: 1 }],
];

/** datetime-local inputs need local time without a timezone. */
function toLocalInput(iso) {
  const date = new Date(iso);
  date.setMinutes(date.getMinutes() - date.getTimezoneOffset());
  return date.toISOString().slice(0, 16);
}

export default function EventForm({ event, onSave, onCancel }) {
  const [form, setForm] = useState(
    event ? { ...event, starts_at: toLocalInput(event.starts_at) } : EMPTY,
  );

  const submit = (e) => {
    e.preventDefault();
    onSave({
      ...form,
      starts_at: new Date(form.starts_at).toISOString(),
      price: Number(form.price),
      seats_available: Number(form.seats_available),
    });
  };

  return (
    <form onSubmit={submit} className="card grid gap-3 sm:grid-cols-2">
      <h2 className="text-lg font-semibold sm:col-span-2">
        {event ? `Update ${event.name}` : "Add an event"}
      </h2>
      {FIELDS.map(([key, label, props]) => (
        <label key={key} className="text-xs font-medium text-slate-600">
          {label}
          <input
            {...props}
            className="field mt-1"
            required
            value={form[key]}
            onChange={(e) => setForm({ ...form, [key]: e.target.value })}
          />
        </label>
      ))}
      <div className="flex gap-2 sm:col-span-2">
        <button className="btn">Save</button>
        <button type="button" className="btn-light" onClick={onCancel}>Close</button>
      </div>
    </form>
  );
}
