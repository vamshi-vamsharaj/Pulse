import "server-only";

const BACKEND_API_URL = process.env.BACKEND_API_URL ?? "http://127.0.0.1:8000/api/v1";
export const ACCESS_TOKEN_COOKIE = "access_token";

interface BackendFetchOptions {
  method?: string;
  body?: unknown;
  token?: string;
  searchParams?: URLSearchParams;
}

export interface BackendResponse {
  status: number;
  body: unknown;
}

/**
 * Server-only fetch wrapper around the FastAPI backend. Never imported by
 * client components — enforced at build time by the `server-only` package.
 */
export async function backendFetch(
  path: string,
  { method = "GET", body, token, searchParams }: BackendFetchOptions = {},
): Promise<BackendResponse> {
  const url = new URL(`${BACKEND_API_URL}${path}`);
  if (searchParams) {
    searchParams.forEach((value, key) => url.searchParams.append(key, value));
  }

  const headers: Record<string, string> = {};
  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
  }
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(url.toString(), {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
    cache: "no-store",
  });

  const text = await response.text();
  const parsed = text ? JSON.parse(text) : null;

  return { status: response.status, body: parsed };
}