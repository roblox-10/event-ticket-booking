import { useState } from "react";
import { api } from "../api";

export default function AuthForm({ onToken }) {
  const [isRegister, setIsRegister] = useState(false);
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (isRegister) await api("/auth/register", { method: "POST", body: form });
      const { access_token } = await api("/auth/login", { method: "POST", body: form });
      await onToken(access_token);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-indigo-100 to-slate-50 px-4">
      <form onSubmit={submit} className="card w-full max-w-sm space-y-4">
        <div>
          <h1 className="text-2xl font-bold">🎟️ TicketHub</h1>
          <p className="text-sm text-slate-500">
            {isRegister ? "Create your account" : "Log in to book tickets"}
          </p>
        </div>
        <label className="block text-sm font-medium">
          Email
          <input className="field mt-1" type="email" name="email" value={form.email} onChange={change} required />
        </label>
        <label className="block text-sm font-medium">
          Password
          <input className="field mt-1" type="password" name="password" value={form.password} onChange={change} minLength={8} required />
        </label>
        {error && <p role="alert" className="text-sm text-red-600">{error}</p>}
        <button className="btn w-full" disabled={busy}>
          {isRegister ? "Register" : "Log in"}
        </button>
        <button
          type="button"
          className="w-full text-sm text-indigo-600 hover:underline"
          onClick={() => { setIsRegister(!isRegister); setError(""); }}
        >
          {isRegister ? "Already registered? Log in" : "New here? Create an account"}
        </button>
      </form>
    </div>
  );
}
