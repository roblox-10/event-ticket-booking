const TOKEN_KEY = "token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token) => localStorage.setItem(TOKEN_KEY, token);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);

/** Turn FastAPI's error shapes into one readable sentence. */
function errorMessage(body) {
  if (typeof body?.detail === "string") return body.detail;
  if (Array.isArray(body?.detail)) {
    return body.detail.map((e) => `${e.loc.at(-1)}: ${e.msg}`).join(", ");
  }
  return "Something went wrong";
}

export async function api(path, { method = "GET", body } = {}) {
  const headers = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(`/api${path}`, {
    method,
    headers,
    body: body && JSON.stringify(body),
  });
  if (response.status === 204) return null;

  const data = await response.json().catch(() => null);
  if (response.ok) return data;

  // An expired session sends the user back to the login form.
  if (response.status === 401 && token) {
    clearToken();
    window.location.assign("/");
  }
  throw new Error(errorMessage(data));
}
