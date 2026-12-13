// UI rules that mirror the server's business rules. The server still enforces them.

export const hasStarted = (event, now = new Date()) =>
  new Date(event.starts_at) <= now;

export const canBook = (event, now = new Date()) =>
  event.seats_available > 0 && !hasStarted(event, now);

export const canCancel = (booking, now = new Date()) =>
  booking.status === "confirmed" && !hasStarted(booking.event, now);

/** Build the search query string from the filter form. */
export function toQuery(filters) {
  const values = { ...filters };
  if (values.date_from) {
    values.date_from = new Date(`${values.date_from}T00:00:00`).toISOString();
  }
  if (values.date_to) {
    values.date_to = new Date(`${values.date_to}T23:59:59`).toISOString();
  }
  const filled = Object.entries(values).filter(([, value]) => value !== "");
  return new URLSearchParams(filled).toString();
}
