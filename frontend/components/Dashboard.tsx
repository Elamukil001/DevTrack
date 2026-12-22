import Link from "next/link";
import {
  FolderKanban,
  CircleCheck,
  Clock3,
  CodeXml,
  ArrowUpRight,
} from "lucide-react";
import {
  BarChart,
  Bar,
  ResponsiveContainer,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
} from "recharts";
import { statuses, type Data } from "@/types";

export default function Dashboard({
  tasks,
  projects,
  learning,
  snippets,
}: Data) {
  const colors = ["#647397", "#9273ff", "#31d4b0"];
  const counts = statuses.map((name, i) => ({
    name,
    value: tasks.filter((t) => t.status === name).length,
    fill: colors[i],
  }));
  const done = counts[2].value;
  const metrics = [
    {
      label: "Projects",
      value: projects.length,
      icon: FolderKanban,
      path: "projects",
      color: "#a890ff",
    },
    {
      label: "Tasks completed",
      value: done + " / " + tasks.length,
      icon: CircleCheck,
      path: "tasks",
      color: "#41dab6",
    },
    {
      label: "Study hours",
      value: +learning.reduce((total, x) => total + x.hours, 0).toFixed(2),
      icon: Clock3,
      path: "learning",
      color: "#68b4ff",
    },
    {
      label: "Code snippets",
      value: snippets.length,
      icon: CodeXml,
      path: "snippets",
      color: "#f4b968",
    },
  ];
  // Match local calendar dates with ISO dates from SQLite.
  const days = Array.from({ length: 7 }, (_, i) => {
    const date = new Date();
    date.setDate(date.getDate() - 6 + i);
    const iso = date.toLocaleDateString("sv-SE");
    return {
      day: date.toLocaleDateString("en-US", { weekday: "short" }),
      Completed: tasks.filter((t) => t.completed_on === iso).length,
    };
  });
  const upcoming = tasks
    .filter((t) => t.status !== "Done" && t.deadline)
    .sort((a, b) => a.deadline!.localeCompare(b.deadline!))
    .slice(0, 5);
  return (
    <div className="grid gap-5">
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-3 md:gap-5">
        {metrics.map((m) => (
          <Link
            key={m.path}
            href={"/" + m.path}
            className="card metric"
            style={{ color: m.color }}
          >
            <div className="row">
              <span className="tile">
                <m.icon />
              </span>
              <ArrowUpRight className="text-slate-500" />
            </div>
            <strong>{m.value}</strong>
            <p>{m.label}</p>
          </Link>
        ))}
      </div>
      <div className="grid lg:grid-cols-[1.6fr_1fr] gap-5">
        <section className="card">
          <div className="row">
            <h2>Tasks completed</h2>
            <small>Last 7 days</small>
          </div>
          <div className="h-56 mt-5">
            <ResponsiveContainer>
              <BarChart data={days}>
                <CartesianGrid
                  vertical={false}
                  stroke="#283149"
                  strokeDasharray="4 5"
                />
                <XAxis
                  dataKey="day"
                  axisLine={false}
                  tickLine={false}
                  tickMargin={10}
                  interval={0}
                />
                <YAxis
                  width={25}
                  allowDecimals={false}
                  domain={[0, "auto"]}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  cursor={{ fill: "#ffffff08" }}
                  contentStyle={{ background: "#121a30", border: "none" }}
                />
                <Bar
                  dataKey="Completed"
                  fill="#9474ff"
                  radius={[6, 6, 0, 0]}
                  maxBarSize={36}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
          {!days.some((d) => d.Completed) && (
            <p>No tasks completed in the last 7 days.</p>
          )}
        </section>
        <section className="card">
          <h2>Task breakdown</h2>
          <div className="relative h-40">
            <ResponsiveContainer>
              <PieChart>
                <Pie
                  data={tasks.length ? counts : [{ value: 1, fill: "#293249" }]}
                  dataKey="value"
                  innerRadius={55}
                  outerRadius={68}
                  stroke="none"
                  paddingAngle={2}
                />
              </PieChart>
            </ResponsiveContainer>
            <div className="absolute inset-0 grid place-content-center text-center">
              <h2>{tasks.length}</h2>
              <small>Total tasks</small>
            </div>
          </div>
          {counts.map((c) => (
            <div key={c.name} className="row py-1">
              <p>
                <span style={{ color: c.fill }}>●</span>　{c.name}
              </p>
              {c.value}
            </div>
          ))}
        </section>
      </div>
      <div className="grid lg:grid-cols-[1.6fr_1fr] gap-5">
        <section className="card">
          <div className="row mb-4">
            <h2>Upcoming deadlines</h2>
            <Link href="/tasks">All tasks →</Link>
          </div>
          {!upcoming.length && <p>No open tasks with deadlines.</p>}
          {upcoming.map((t) => (
            <div className="row entry" key={t.id}>
              <div>
                {t.title}
                <p>{projects.find((p) => p.id === t.project_id)?.name}</p>
              </div>
              <small className="shrink-0">{t.deadline}</small>
            </div>
          ))}
        </section>
        <section className="card">
          <div className="row">
            <h2>Learning progress</h2>
            <Link href="/learning">View all →</Link>
          </div>
          {!learning.length && (
            <p className="mt-4">Add a topic to track your studies.</p>
          )}
          {learning.slice(0, 3).map((l) => (
            <div key={l.id} className="mt-4">
              <div className="row">
                {l.topic}
                <small>{l.progress}%</small>
              </div>
              <progress value={l.progress} max="100" />
            </div>
          ))}
        </section>
      </div>
    </div>
  );
}
