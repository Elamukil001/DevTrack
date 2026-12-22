import { useEffect, useRef } from "react";
import { X } from "lucide-react";
import { statuses, type Item, type Resource, type Project } from "@/types";

export const labels = {
  projects: "project",
  tasks: "task",
  snippets: "snippet",
  learning: "topic",
};
export type EditorState = { resource: Resource; item?: Item };
type Props = EditorState & {
  projects: Project[];
  close: () => void;
  submit: (body: object) => void;
  busy: boolean;
  error: string;
};

export default function Editor({
  resource,
  item,
  projects,
  close,
  submit,
  busy,
  error,
}: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    dialog.current?.showModal();
  }, []);
  const action = item ? "Save changes" : "Add " + labels[resource];
  function field(name: string, label: string, type = "text") {
    const value = String(Reflect.get(item ?? {}, name) ?? "");
    return (
      <label>
        {label}
        {type === "textarea" ? (
          <textarea
            name={name}
            required={name === "code"}
            rows={name === "code" ? 8 : 4}
            maxLength={name === "code" ? 50000 : 1000}
            defaultValue={value}
          />
        ) : (
          <input
            name={name}
            type={type}
            required={type !== "date"}
            maxLength={120}
            min={type === "number" ? 0 : undefined}
            max={
              name === "progress" ? 100 : name === "hours" ? 100000 : undefined
            }
            step={name === "hours" ? "any" : undefined}
            defaultValue={value}
          />
        )}
      </label>
    );
  }
  const task = item && "project_id" in item ? item : null;
  return (
    <dialog
      ref={dialog}
      onCancel={(e) => {
        e.preventDefault();
        if (!busy) close();
      }}
    >
      <form
        className="grid gap-4"
        onSubmit={(e) => {
          e.preventDefault();
          const data: Record<string, unknown> = Object.fromEntries(
            new FormData(e.currentTarget),
          );
          for (const key of ["project_id", "hours", "progress"])
            if (key in data) data[key] = Number(data[key]);
          if (data.deadline === "") data.deadline = null;
          submit(data);
        }}
      >
        <div className="row">
          <h2>{item ? "Edit " + labels[resource] : action}</h2>
          <button
            type="button"
            disabled={busy}
            aria-label="Close"
            onClick={close}
          >
            <X />
          </button>
        </div>
        {resource === "projects" && (
          <>
            {field("name", "Project name")}
            {field("description", "Description", "textarea")}
          </>
        )}
        {resource === "tasks" && (
          <>
            {field("title", "Task title")}
            <label>
              Project
              <select name="project_id" defaultValue={task?.project_id}>
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
            </label>
            <div className="grid grid-cols-2 gap-3">
              <label>
                Priority
                <select
                  name="priority"
                  defaultValue={task?.priority ?? "Medium"}
                >
                  {["Low", "Medium", "High"].map((p) => (
                    <option key={p}>{p}</option>
                  ))}
                </select>
              </label>
              <label>
                Status
                <select name="status" defaultValue={task?.status}>
                  {statuses.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
              </label>
            </div>
            {field("deadline", "Deadline (optional)", "date")}
          </>
        )}
        {resource === "snippets" && (
          <>
            {field("title", "Title")}
            {field("language", "Language")}
            {field("code", "Code", "textarea")}
          </>
        )}
        {resource === "learning" && (
          <>
            {field("technology", "Technology")}
            {field("topic", "Topic")}
            {field("hours", "Study hours", "number")}
            {field("progress", "Completion (%)", "number")}
          </>
        )}
        {error && <p role="alert">{error}</p>}
        <button className="primary" disabled={busy}>
          {busy ? "Saving…" : action}
        </button>
      </form>
    </dialog>
  );
}
