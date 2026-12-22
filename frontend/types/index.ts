export const statuses = ["To do", "In progress", "Done"] as const;
export interface Project {
  id: number;
  name: string;
  description: string;
}
export interface Task {
  id: number;
  title: string;
  project_id: number;
  status: (typeof statuses)[number];
  priority: "Low" | "Medium" | "High";
  deadline: string | null;
  completed_on: string | null;
}
export interface Snippet {
  id: number;
  title: string;
  language: string;
  code: string;
}
export interface Study {
  id: number;
  technology: string;
  topic: string;
  hours: number;
  progress: number;
}
export interface Data {
  projects: Project[];
  tasks: Task[];
  snippets: Snippet[];
  learning: Study[];
}
export type Resource = keyof Data;
export type Item = Project | Task | Snippet | Study;
