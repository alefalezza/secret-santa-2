import { useEffect, useState } from "react";
import { gameApi } from "./api/client";

// Placeholder page: checks that the frontend can reach the backend.
export default function App() {
  const [status, setStatus] = useState("checking...");

  useEffect(() => {
    gameApi
      .getHealth()
      .then((health) => setStatus(health.status))
      .catch(() => setStatus("backend not reachable"));
  }, []);

  return (
    <main>
      <h1>Secret Santa</h1>
      <p>Backend status: {status}</p>
    </main>
  );
}
