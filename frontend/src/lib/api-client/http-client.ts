import { resolveBrowserApiBaseUrl } from "@/lib/config/env";
import { ApiClientError, isApiErrorPayload } from "@/lib/api-client/errors";

type HttpMethod = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

export async function httpClient<T>(
  path: string,
  init?: RequestInit & { method?: HttpMethod },
): Promise<T> {
  const response = await fetch(`${resolveBrowserApiBaseUrl()}${path}`, {
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  const contentType = response.headers.get("content-type") ?? "";
  const isJson = contentType.includes("application/json");
  const body = isJson ? await response.json() : await response.text();

  if (!response.ok) {
    if (isApiErrorPayload(body)) {
      throw new ApiClientError({
        ...body,
        status: response.status,
      });
    }

    const message =
      typeof body === "string" ? body : `Request failed with status ${response.status}`;
    throw new Error(message || `Request failed with status ${response.status}`);
  }

  return body as T;
}
