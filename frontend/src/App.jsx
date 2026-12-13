import { useEffect, useState } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { api, clearToken, getToken, setToken } from "./api";
import AuthForm from "./components/AuthForm";
import Navbar from "./components/Navbar";
import Events from "./pages/Events";
import MyBookings from "./pages/MyBookings";

export default function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(getToken()));

  const loadUser = () =>
    api("/auth/me")
      .then(setUser)
      .catch(() => clearToken())
      .finally(() => setLoading(false));

  useEffect(() => {
    if (getToken()) loadUser();
  }, []);

  const login = async (token) => {
    setToken(token);
    await loadUser();
  };

  const logout = () => {
    clearToken();
    setUser(null);
  };

  if (loading) return <p className="p-8 text-center text-slate-500">Loading…</p>;

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {!user ? (
        <AuthForm onToken={login} />
      ) : (
        <>
          <Navbar user={user} onLogout={logout} />
          <main className="mx-auto max-w-5xl px-4 py-8">
            <Routes>
              <Route path="/" element={<Events isAdmin={user.role === "admin"} />} />
              <Route path="/bookings" element={<MyBookings />} />
              <Route path="*" element={<Navigate to="/" />} />
            </Routes>
          </main>
        </>
      )}
    </div>
  );
}
