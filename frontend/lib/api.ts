import type { Data, Resource, Task } from "@/types";
const base = (
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

async function request<T>(
  path: string,
  method = "GET",
  body?: object,
): Promise<T> {
  const response = await fetch(base + "/" + path, {
    method,
    cache: "no-store",
    headers: body ? { "Content-Type": "application/json" } : {},
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    const { detail } = await response.json();
    throw new Error(
      Array.isArray(detail)
        ? detail.map((e) => e.loc.at(-1) + ": " + e.msg).join(", ")
        : detail || "Request failed",
    );
  }
  return response.status === 204 ? (undefined as T) : response.json();
}

export async function loadData(): Promise<Data & { demo: boolean }> {
  const [health, projects, tasks, snippets, learning] = await Promise.all([
    request<{ demo: boolean }>("health"),
    request<Data["projects"]>("projects"),
    request<Task[]>("tasks"),
    request<Data["snippets"]>("snippets"),
    request<Data["learning"]>("learning"),
  ]);
  return { projects, tasks, snippets, learning, demo: health.demo !== false };
}
export function save(resource: Resource, body: object, id?: number) {
  return id
    ? request(resource + "/" + id, "PUT", body)
    : request(resource, "POST", body);
}
export function remove(resource: Resource, id: number) {
  return request(resource + "/" + id, "DELETE");
}
