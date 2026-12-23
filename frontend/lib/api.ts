import type { Data, Resource, Task } from "@/types";
const base = "/api";

export async function request<T>(
  path: string,
  method = "GET",
  body?: object,
): Promise<T> {
  const response = await fetch(base + "/" + path, {
    method,
    cache: "no-store",
    headers: { "X-DevTrack": "1", "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).catch(() => {
    throw new Error("Could not reach DevTrack. Check your connection and try again.");
  });
  if (response.status === 204) return undefined as T;

  const fallback = response.status >= 500
    ? "DevTrack is temporarily unavailable. Please try again later."
    : "Unexpected response from DevTrack. Please retry.";
  const payload = await response.json().catch(() => null);
  if (!response.ok || payload === null) {
    const detail = payload?.detail;
    const message = Array.isArray(detail)
      ? detail.map((e) => e?.msg).filter(Boolean).join(", ")
      : detail;
    throw new Error(
      response.status < 500 && typeof message === "string" && message
        ? message
        : fallback + " (HTTP " + response.status + ")",
    );
  }
  return payload as T;
}

export async function loadData(): Promise<Data & { email: string | null; demoOnly: boolean; demo: boolean }> {
  const [health, projects, tasks, snippets, learning] = await Promise.all([
    request<{ email: string | null; demoOnly: boolean }>("auth/me"),
    request<Data["projects"]>("projects"),
    request<Task[]>("tasks"),
    request<Data["snippets"]>("snippets"),
    request<Data["learning"]>("learning"),
  ]);
  return { projects, tasks, snippets, learning, ...health, demo: !health.email };
}
export function save(resource: Resource, body: object, id?: number) {
  return id
    ? request(resource + "/" + id, "PUT", body)
    : request(resource, "POST", body);
}
export function remove(resource: Resource, id: number) {
  return request(resource + "/" + id, "DELETE");
}
