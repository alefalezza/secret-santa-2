import { describe, expect, it } from "vitest";
import { toApiError } from "./errors";
import { Configuration, ErrorCode, ParticipantApi } from "./generated";

// The real generated client, with a fake fetch in place of the network
function clientWithFetch(fetchApi: typeof fetch): ParticipantApi {
  return new ParticipantApi(new Configuration({ basePath: "/api", fetchApi }));
}

async function errorOf(call: Promise<unknown>): Promise<unknown> {
  try {
    await call;
  } catch (error) {
    return error;
  }
  throw new Error("the call did not fail");
}

describe("toApiError", () => {
  it("returns the error code when the API answers with an error", async () => {
    const client = clientWithFetch(async () =>
      Response.json({ detail: "Name already in use", error_code: "duplicate_name" }, { status: 409 }),
    );

    const error = await errorOf(client.register({ registrationRequest: { name: "Anna" } }));

    expect(await toApiError(error)).toEqual({ kind: "response", errorCode: ErrorCode.DuplicateName });
  });

  it("returns a network error when the request gets no response", async () => {
    const client = clientWithFetch(async () => {
      throw new TypeError("Failed to fetch");
    });

    const error = await errorOf(client.getMe());

    expect(await toApiError(error)).toEqual({ kind: "network" });
  });
});
