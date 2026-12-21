import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

// Where the dev server forwards /api: the backend exposed on the host by default,
// the "backend" service when running in Docker (set in docker-compose.yml).
const backendUrl = process.env.BACKEND_URL ?? "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    host: "0.0.0.0",
    port: 5173,
    // The browser only talks to this server; requests to /api are forwarded
    // to the backend (the /api prefix is removed). Being same-origin, cookies just work.
    proxy: {
      "/api": {
        target: backendUrl,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
  test: {
    // Tests render the components in a simulated browser, without a backend
    environment: "jsdom",
    setupFiles: ["src/test/setup.ts"],
  },
});
