import { useState } from "react";

const EMPTY = { name: "", venue: "", category: "", date_from: "", date_to: "", min_price: "", max_price: "" };

const FIELDS = [
  ["name", "Name", "text"],
  ["venue", "Venue", "text"],
  ["category", "Category", "text"],
  ["date_from", "From date", "date"],
  ["date_to", "To date", "date"],
  ["min_price", "Min price", "number"],
  ["max_price", "Max price", "number"],
];

export default function EventFilters({ onSearch }) {
  const [filters, setFilters] = useState(EMPTY);

  const submit = (e) => {
    e.preventDefault();
    onSearch(filters);
  };

  const reset = () => {
    setFilters(EMPTY);
    onSearch(EMPTY);
  };

  return (
    <form onSubmit={submit} className="card grid gap-3 sm:grid-cols-4">
      {FIELDS.map(([key, label, type]) => (
        <label key={key} className="text-xs font-medium text-slate-600">
          {label}
          <input
            className="field mt-1"
            type={type}
            min={type === "number" ? 0 : undefined}
            value={filters[key]}
            onChange={(e) => setFilters({ ...filters, [key]: e.target.value })}
          />
        </label>
      ))}
      <div className="flex items-end gap-2">
        <button className="btn flex-1">Search</button>
        <button type="button" className="btn-light" onClick={reset}>Clear</button>
      </div>
    </form>
  );
}
