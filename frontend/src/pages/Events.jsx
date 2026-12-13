import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import EventCard from "../components/EventCard";
import EventFilters from "../components/EventFilters";
import EventForm from "../components/EventForm";
import Notice from "../components/Notice";
import { toQuery } from "../rules";

export default function Events({ isAdmin }) {
  const [events, setEvents] = useState(null);
  const [query, setQuery] = useState("");
  const [notice, setNotice] = useState(null);
  // null = closed, {} = new event, {event} = editing
  const [editor, setEditor] = useState(null);

  const load = useCallback(
    () =>
      api(query ? `/events/search?${query}` : "/events")
        .then(setEvents)
        .catch((err) => setNotice({ text: err.message, isError: true })),
    [query],
  );

  useEffect(() => {
    load();
  }, [load]);

  /** Run an API action, report the outcome and refresh the list. */
  const run = async (action, success) => {
    try {
      await action();
      setNotice({ text: success });
      return true;
    } catch (err) {
      setNotice({ text: err.message, isError: true });
      return false;
    } finally {
      await load();
    }
  };

  const book = (event, tickets) =>
    run(
      () => api(`/events/${event.id}/book`, { method: "POST", body: { tickets } }),
      `Booked ${tickets} ticket(s) for ${event.name}`,
    );

  const addSeats = (event, seats) =>
    run(
      () => api(`/events/${event.id}/add-seats`, { method: "POST", body: { seats } }),
      `Added ${seats} seats to ${event.name}`,
    );

  const remove = (event) => {
    if (!window.confirm(`Delete ${event.name}?`)) return;
    run(() => api(`/events/${event.id}`, { method: "DELETE" }), "Event deleted");
  };

  const save = async (body) => {
    const id = editor.event?.id;
    const saved = await run(
      () => api(id ? `/events/${id}` : "/events", { method: id ? "PUT" : "POST", body }),
      "Event saved",
    );
    if (saved) setEditor(null);
  };

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Upcoming events</h1>
        {isAdmin && <button className="btn" onClick={() => setEditor({})}>+ Add event</button>}
      </div>
      <Notice notice={notice} />
      {editor && (
        <EventForm key={editor.event?.id ?? "new"} event={editor.event} onSave={save} onCancel={() => setEditor(null)} />
      )}
      <EventFilters onSearch={(filters) => setQuery(toQuery(filters))} />
      {events === null && <p className="text-slate-500">Loading events…</p>}
      {events?.length === 0 && <p className="card text-center text-slate-500">No events found.</p>}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {events?.map((event) => (
          <EventCard
            key={event.id}
            event={event}
            isAdmin={isAdmin}
            onBook={book}
            onAddSeats={addSeats}
            onDelete={remove}
            onEdit={(selected) => { setEditor({ event: selected }); window.scrollTo(0, 0); }}
          />
        ))}
      </div>
    </div>
  );
}
