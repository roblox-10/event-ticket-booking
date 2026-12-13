import { describe, expect, it } from "vitest";
import { canBook, canCancel, toQuery } from "./rules";

const now = new Date("2026-12-13T12:00:00Z");
const future = "2026-12-20T12:00:00Z";
const past = "2026-12-01T12:00:00Z";

describe("canBook", () => {
  it("allows an upcoming event with seats", () => {
    expect(canBook({ starts_at: future, seats_available: 1 }, now)).toBe(true);
  });
  it("blocks a sold out event", () => {
    expect(canBook({ starts_at: future, seats_available: 0 }, now)).toBe(false);
  });
  it("blocks an event that has started", () => {
    expect(canBook({ starts_at: past, seats_available: 5 }, now)).toBe(false);
  });
});

describe("canCancel", () => {
  const booking = (status, starts_at) => ({ status, event: { starts_at } });

  it("allows a confirmed booking before the event", () => {
    expect(canCancel(booking("confirmed", future), now)).toBe(true);
  });
  it("blocks cancelled bookings and started events", () => {
    expect(canCancel(booking("cancelled", future), now)).toBe(false);
    expect(canCancel(booking("confirmed", past), now)).toBe(false);
  });
});

describe("toQuery", () => {
  it("drops empty filters and keeps zero", () => {
    expect(toQuery({ name: "rock", venue: "", min_price: "0" })).toBe(
      "name=rock&min_price=0",
    );
  });
  it("turns picked days into a full local-day range", () => {
    const query = new URLSearchParams(
      toQuery({ date_from: "2026-12-20", date_to: "2026-12-20" }),
    );
    const hours =
      (new Date(query.get("date_to")) - new Date(query.get("date_from"))) / 36e5;
    expect(hours).toBeGreaterThan(23.9);
  });
});
