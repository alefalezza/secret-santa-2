/**
 * The only place that creates the generated API classes.
 * Tests replace this module with a fake client (vi.mock).
 */
import { AdminApi, Configuration, GameApi, ParticipantApi } from "./generated";

// Same-origin requests through the Vite proxy: the browser sends the cookies by itself.
const configuration = new Configuration({ basePath: "/api" });

export const gameApi = new GameApi(configuration);
export const participantApi = new ParticipantApi(configuration);
export const adminApi = new AdminApi(configuration);
