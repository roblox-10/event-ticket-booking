import { NavLink } from "react-router-dom";

const linkClass = ({ isActive }) =>
  `text-sm font-medium ${isActive ? "text-indigo-600" : "text-slate-600 hover:text-slate-900"}`;

export default function Navbar({ user, onLogout }) {
  return (
    <header className="border-b border-slate-200 bg-white">
      <nav className="mx-auto flex max-w-5xl flex-wrap items-center gap-4 px-4 py-3">
        <span className="text-lg font-bold">🎟️ TicketHub</span>
        <NavLink to="/" end className={linkClass}>Events</NavLink>
        <NavLink to="/bookings" className={linkClass}>My Bookings</NavLink>
        <span className="ml-auto text-sm text-slate-500">
          {user.email}
          {user.role === "admin" && (
            <span className="ml-2 rounded-full bg-amber-100 px-2 py-0.5 text-xs font-semibold text-amber-800">Admin</span>
          )}
        </span>
        <button className="btn-light" onClick={onLogout}>Log out</button>
      </nav>
    </header>
  );
}
