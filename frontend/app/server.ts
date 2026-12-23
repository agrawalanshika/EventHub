export const base = process.env.API_BASE_URL || "http://127.0.0.1:8000/api";
export const session = "eh_session";
export function backend(
  path: string,
  token?: string,
  options: RequestInit = {},
) {
  return fetch(base + path, {
    cache: "no-store",
    ...options,
    redirect: "error",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: "Bearer " + token } : {}),
      ...options.headers,
    },
    signal: AbortSignal.timeout(38000),
  });
}
