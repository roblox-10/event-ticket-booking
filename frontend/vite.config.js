import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  // Forward API calls to FastAPI, so no CORS setup is needed in development.
  server: { proxy: { "/api": "http://127.0.0.1:8000" } },
});
