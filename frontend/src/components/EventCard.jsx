import { useState } from "react";
import { dateTime, money } from "../format";
import { canBook, hasStarted } from "../rules";

export default function EventCard({ event, isAdmin, onBook, onEdit, onDelete, onAddSeats }) {
  const [tickets, setTickets] = useState(1);
  const [seats, setSeats] = useState(10);
  const bookable = canBook(event);
  const label = hasStarted(event) ? "Started" : event.seats_available === 0 ? "Sold out" : "Book";

  return (
    <article className="card flex flex-col gap-3">
      <div className="flex items-start justify-between gap-2">
        <h3 className="text-lg font-semibold">{event.name}</h3>
        <span className="rounded-full bg-indigo-50 px-2 py-0.5 text-xs font-medium capitalize text-indigo-700">
          {event.category}
        </span>
      </div>
      <div className="text-sm text-slate-600">
        <p>📍 {event.venue}</p>
        <p>🗓️ {dateTime(event.starts_at)}</p>
        <p className="text-xs text-slate-400">Code: {event.code}</p>
      </div>
      <div className="flex items-end justify-between">
        <p className="text-xl font-bold">{money(event.price)}</p>
        <p className={`text-sm ${event.seats_available ? "text-emerald-600" : "text-red-600"}`}>
          {event.seats_available} seats left
        </p>
      </div>
      <form
        className="mt-auto flex gap-2"
        onSubmit={(e) => { e.preventDefault(); onBook(event, Number(tickets)); }}
      >
        <input
          aria-label="Number of tickets"
          className="field w-20"
          type="number"
          min={1}
          max={event.seats_available}
          step={1}
          required
          value={tickets}
          disabled={!bookable}
          onChange={(e) => setTickets(e.target.value)}
        />
        <button className="btn flex-1" disabled={!bookable}>{label}</button>
      </form>
      {isAdmin && (
        <div className="space-y-2 border-t border-slate-100 pt-3">
          <form
            className="flex gap-2"
            onSubmit={(e) => { e.preventDefault(); onAddSeats(event, Number(seats)); }}
          >
            <input aria-label="Seats to add" className="field w-20" type="number" min={1} step={1} required value={seats} onChange={(e) => setSeats(e.target.value)} />
            <button className="btn-light flex-1">Add seats</button>
          </form>
          <div className="flex gap-2">
            <button className="btn-light flex-1" onClick={() => onEdit(event)}>Edit</button>
            <button className="btn-light flex-1 !text-red-600" onClick={() => onDelete(event)}>Delete</button>
          </div>
        </div>
      )}
    </article>
  );
}
