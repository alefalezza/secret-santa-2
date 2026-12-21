/**
 * Turns the exceptions of the generated client into the error the pages show.
 * The only place that reads the body of an API error.
 */
import { type ErrorCode, FetchError, ModelErrorFromJSON, ResponseError } from "./generated";

/** Why a call to the API failed. */
export type ApiError =
  // The server did not answer at all
  | { kind: "network" }
  // The server answered with an error: errorCode tells the cause
  | { kind: "response"; errorCode: ErrorCode };

export async function toApiError(error: unknown): Promise<ApiError> {
  if (error instanceof ResponseError) {
    const body = ModelErrorFromJSON(await error.response.json());
    return { kind: "response", errorCode: body.errorCode };
  }
  if (error instanceof FetchError) {
    return { kind: "network" };
  }
  // Not an API error: a bug in the frontend, which must not be hidden
  throw error;
}
