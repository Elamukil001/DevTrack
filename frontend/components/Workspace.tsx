"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import {
  LayoutDashboard,
  FolderKanban,
  Columns3,
  CodeXml,
  GraduationCap,
  Terminal,
  Plus,
  Pencil,
  Trash2,
  Copy,
  CalendarDays,
} from "lucide-react";
import { request, loadData, remove, save } from "@/lib/api";
import { statuses, type Resource, type Data, type Item } from "@/types";
import Editor, { labels, type EditorState } from "./Editor";
import Dashboard from "./Dashboard";

const navigation = {
  dashboard: LayoutDashboard,
  projects: FolderKanban,
  tasks: Columns3,
  snippets: CodeXml,
  learning: GraduationCap,
};
type Page = keyof typeof navigation;
const subtitles = {
  dashboard: "A snapshot of your development activity.",
  projects: "Organize your work and track delivery.",
  tasks: "Move work forward with the status menu on each card.",
  snippets: "Keep useful code within reach.",
  learning: "Track topics, time and progress.",
};

export default function Workspace({ page }: { page: Page }) {
  const [data, setData] = useState<Data & { demo: boolean; email: string | null; demoOnly: boolean }>();
  const [editor, setEditor] = useState<EditorState>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [filter, setFilter] = useState("All");
  const [query, setQuery] = useState("");
  const [copied, setCopied] = useState<number>();
  const connectionError =
    "Could not load your workspace. Check the API connection and retry.";
  async function refresh() {
    setError("");
    try {
      setData(await loadData());
    } catch {
      setError(connectionError);
    }
  }
  useEffect(() => {
    let active = true;
    loadData()
      .then((result) => {
        if (active) setData(result);
      })
      .catch(() => {
        if (active) setError(connectionError);
      });
    return () => {
      active = false;
    };
  }, []);

  // Fetch fresh totals after every successful write.
  async function change(operation: () => Promise<unknown>) {
    setBusy(true);
    setError("");
    try {
      await operation();
      setEditor(undefined);
      await refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not save changes");
    } finally {
      setBusy(false);
    }
  }
  function open(resource: Resource, item?: Item) {
    setError("");
    setEditor({ resource, item });
  }
  function actions(resource: Resource, item: Item) {
    return (
      <div className="flex gap-2">
        <button
          disabled={busy || data?.demo}
          aria-label="Edit"
          title="Edit"
          onClick={() => open(resource, item)}
        >
          <Pencil />
        </button>
        <button
          disabled={busy || data?.demo}
          aria-label="Delete"
          title="Delete"
          onClick={() => {
            if (confirm("Delete this " + labels[resource] + "?"))
              change(() => remove(resource, item.id));
          }}
        >
          <Trash2 />
        </button>
      </div>
    );
  }
  const target = page === "dashboard" ? "tasks" : page;
  const needsProject = target === "tasks" && !data?.projects.length;
  const results = data?.snippets.filter((s) =>
    [s.title, s.language, s.code].some((value) =>
      value.toLowerCase().includes(query.trim().toLowerCase()),
    ),
  );
  return (
    <>
      <aside>
        <Link href="/" className="brand">
          <span>
            <Terminal />
          </span>
          DevTrack
        </Link>
        <nav>
          {(Object.keys(navigation) as Page[]).map((key) => {
            const Icon = navigation[key];
            return (
              <Link
                key={key}
                aria-current={page === key ? "page" : undefined}
                href={key === "dashboard" ? "/" : "/" + key}
              >
                <Icon />
                {key}
              </Link>
            );
          })}
        </nav>
        <footer>
          <span className="avatar">D</span>
          <div>
            Developer<p>{data?.demo ? "Demo workspace" : "Private workspace"}</p>
          </div>
        </footer>
      </aside>
      <main>
        <div className="flex flex-wrap justify-end items-center gap-4 mb-5 text-sm">
          {data?.email ? <>
            <span className="truncate">{data.email}</span>
            <button onClick={async () => {
              try {
                await request("auth/logout", "POST");
                window.location.replace("/");
              } catch { setError("Sign out failed. Please retry."); }
            }}>Sign out</button>
          </> : !data?.demoOnly && <>
            <Link href="/login">Sign in</Link>
            <Link className="text-violet-300" href="/signup">Create account</Link>
          </>}
        </div>
        <header className="row">
          <div>
            <h1>{page}</h1>
            <p>
              {data?.demo
                ? "Read-only demo - Fictional sample data"
                : subtitles[page]}
            </p>
          </div>
          <button
            className="primary shrink-0"
            disabled={!data || busy || data.demo}
            onClick={() => open(needsProject ? "projects" : target)}
          >
            <Plus />
            Add {labels[needsProject ? "projects" : target]}
          </button>
        </header>
        {error && !editor && (
          <div role="alert" className="row mb-4">
            {error}
            <button onClick={refresh}>Reload</button>
          </div>
        )}
        {!data && !error && <p role="status">Loading workspace…</p>}
        {data && (
          <>
            {page === "dashboard" && <Dashboard {...data} />}
            {!data.demo && page !== "dashboard" && !data[page].length && (
              <div className="card text-center mb-5">
                <h2>
                  {needsProject
                    ? "Create a project first"
                    : "Add your first " + labels[page]}
                </h2>
                <p>
                  {needsProject
                    ? "Every task belongs to a project."
                    : "Use the add button above to get started."}
                </p>
              </div>
            )}
            {page === "projects" && (
              <div className="cards">
                {data.projects.map((p) => {
                  const tasks = data.tasks.filter((t) => t.project_id === p.id);
                  const done = tasks.filter((t) => t.status === "Done").length;
                  return (
                    <article className="card" key={p.id}>
                      <div className="row">
                        <FolderKanban className="text-violet-400" />
                        {actions(page, p)}
                      </div>
                      <h2>{p.name}</h2>
                      <p>{p.description}</p>
                      <small>
                        {done} of {tasks.length} tasks done
                      </small>
                      <progress value={done} max={tasks.length || 1} />
                    </article>
                  );
                })}
              </div>
            )}
            {page === "tasks" && (
              <>
                <div className="flex gap-2 flex-wrap mb-6">
                  {["All", ...statuses].map((s) => (
                    <button
                      className="chip"
                      key={s}
                      aria-pressed={filter === s}
                      onClick={() => setFilter(s)}
                    >
                      {s}
                    </button>
                  ))}
                </div>
                <div
                  className={
                    filter === "All"
                      ? "grid md:grid-cols-3 gap-4"
                      : "grid gap-4"
                  }
                >
                  {statuses
                    .filter((s) => filter === "All" || filter === s)
                    .map((status) => {
                      const tasks = data.tasks.filter(
                        (t) => t.status === status,
                      );
                      return (
                        <section key={status}>
                          <h2 className="mb-4">
                            {status} <small>({tasks.length})</small>
                          </h2>
                          {!tasks.length && (
                            <p className="empty">No tasks here</p>
                          )}
                          {tasks.map((t) => (
                            <article key={t.id} className="card mb-4">
                              <div className="row">
                                <small className={t.priority}>
                                  {t.priority}
                                </small>
                                {actions(page, t)}
                              </div>
                              <h3>{t.title}</h3>
                              <p>
                                {
                                  data.projects.find(
                                    (p) => p.id === t.project_id,
                                  )?.name
                                }
                              </p>
                              {t.deadline && (
                                <small className="flex items-center gap-2">
                                  <CalendarDays />
                                  {t.deadline}
                                </small>
                              )}
                              <select
                                aria-label={"Status for " + t.title}
                                value={status}
                                disabled={busy || data?.demo}
                                onChange={(e) =>
                                  change(() =>
                                    save(
                                      "tasks",
                                      { ...t, status: e.target.value },
                                      t.id,
                                    ),
                                  )
                                }
                              >
                                {statuses.map((s) => (
                                  <option key={s}>{s}</option>
                                ))}
                              </select>
                            </article>
                          ))}
                        </section>
                      );
                    })}
                </div>
              </>
            )}
            {page === "snippets" && (
              <>
                <input
                  type="search"
                  placeholder="Search title, language or code"
                  aria-label="Search snippets"
                  className="mb-5"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                />
                {query && !results?.length && <p>No matching snippets.</p>}
                <div className="cards">
                  {results?.map((s) => (
                    <article className="card" key={s.id}>
                      <div className="row">
                        <h2>{s.title}</h2>
                        {actions(page, s)}
                      </div>
                      <small>{s.language}</small>
                      <pre>{s.code}</pre>
                      <button
                        onClick={async () => {
                          try {
                            await navigator.clipboard.writeText(s.code);
                            setCopied(s.id);
                            setTimeout(() => setCopied(undefined), 1800);
                          } catch {
                            setError(
                              "Clipboard unavailable. Select the code to copy manually.",
                            );
                          }
                        }}
                      >
                        <Copy />
                        {copied === s.id ? "Copied" : "Copy code"}
                      </button>
                    </article>
                  ))}
                </div>
              </>
            )}
            {page === "learning" && (
              <div className="cards">
                {data.learning.map((l) => (
                  <article key={l.id} className="card">
                    <div className="row">
                      <span className="text-violet-300">{l.technology}</span>
                      {actions(page, l)}
                    </div>
                    <h2>{l.topic}</h2>
                    <div className="row">
                      <p>{l.hours} hours</p>
                      {l.progress}%
                    </div>
                    <progress value={l.progress} max="100" />
                  </article>
                ))}
              </div>
            )}
            {editor && (
              <Editor
                {...editor}
                projects={data.projects}
                error={error}
                busy={busy}
                close={() => {
                  setError("");
                  setEditor(undefined);
                }}
                submit={(body) =>
                  change(() => save(editor.resource, body, editor.item?.id))
                }
              />
            )}
          </>
        )}
      </main>
    </>
  );
}
