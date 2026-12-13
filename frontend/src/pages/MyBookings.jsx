import { useEffect, useState } from "react";
import { api } from "../api";
import Notice from "../components/Notice";
import { dateTime, money } from "../format";
import { canCancel } from "../rules";

export default function MyBookings() {
  const [bookings, setBookings] = useState(null);
  const [notice, setNotice] = useState(null);

  const load = () =>
    api("/bookings/me")
      .then(setBookings)
      .catch((err) => setNotice({ text: err.message, isError: true }));

  useEffect(() => {
    load();
  }, []);

  const cancel = async (booking) => {
    try {
      await api(`/bookings/${booking.id}/cancel`, { method: "POST" });
      setNotice({ text: "Booking cancelled" });
    } catch (err) {
      setNotice({ text: err.message, isError: true });
    }
    await load();
  };

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">My bookings</h1>
      <Notice notice={notice} />
      {bookings === null && <p className="text-slate-500">Loading bookings…</p>}
      {bookings?.length === 0 && <p className="card text-center text-slate-500">You have no bookings yet.</p>}
      {bookings?.map((booking) => (
        <article key={booking.id} className="card flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="font-semibold">{booking.event.name}</h3>
            <p className="text-sm text-slate-600">{booking.event.venue} · {dateTime(booking.event.starts_at)}</p>
            <p className="text-sm text-slate-600">
              {booking.tickets} ticket(s) · {money(booking.total_price)} · booked {dateTime(booking.booked_at)}
            </p>
          </div>
          <div className="flex items-center gap-3">
            <span className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${booking.status === "confirmed" ? "bg-emerald-50 text-emerald-700" : "bg-slate-100 text-slate-500"}`}>
              {booking.status}
            </span>
            {canCancel(booking) && <button className="btn-light" onClick={() => cancel(booking)}>Cancel</button>}
          </div>
        </article>
      ))}
    </div>
  );
}
