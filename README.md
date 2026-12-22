# DevTrack – Developer Productivity Hub

[Live demo](https://dev-track-mocha.vercel.app/) · [API health](https://devtrack-qqyc.onrender.com/health) · [API reference](https://devtrack-qqyc.onrender.com/docs) · [GitHub](https://github.com/Elamukil001/DevTrack)

A single-user productivity workspace for tracking software projects, reusable code and study goals. Local development is free and requires no cloud account. See the [study guide](LEARNING_GUIDE.md) for a walkthrough, interview questions and exercises.

## Features

- Dashboard with a seven-day completion chart, status breakdown, study hours and upcoming deadlines
- Project management with completion bars and protection against deleting linked tasks
- Kanban board with project assignments, priorities, deadlines, status menus and filters
- Snippet library with search across titles, languages and code, plus clipboard copy
- Learning tracker with hours per topic and manually entered completion percentages
- Read-only public demo with fictional records, filtering, search and clipboard access

## Screenshots

Select a screenshot to open the full-size capture from the live demo.

[![Dashboard with weekly activity, task status and learning progress](docs/screenshots/dashboard.png)](docs/screenshots/dashboard.png)

| Projects | Tasks |
| --- | --- |
| [![Project completion bars](docs/screenshots/projects.png)](docs/screenshots/projects.png) | [![Kanban board grouped by status](docs/screenshots/tasks.png)](docs/screenshots/tasks.png) |
| **Snippets** | **Learning** |
| [![Searchable code examples](docs/screenshots/snippets.png)](docs/screenshots/snippets.png) | [![Study hours and topic progress](docs/screenshots/learning.png)](docs/screenshots/learning.png) |

## Stack and architecture

| Layer | Implementation |
| --- | --- |
| frontend/app and components | Next.js App Router, React, TypeScript, Tailwind CSS, Lucide and Recharts |
| frontend/lib/api.ts | Browser requests to the FastAPI REST endpoints |
| backend/main.py, routers and schemas.py | Uvicorn, FastAPI, Pydantic and Swagger |
| backend/database.py and models.py | SQLAlchemy with local SQLite or optional PostgreSQL via psycopg |
| Quality checks | Pytest, ESLint, TypeScript and Next.js build in .github/workflows/checks.yml |

Dashboard metrics are computed in the browser from API collections. The API reads committed database rows on each request. No Next.js API routes are used.

The public UI on Vercel reads directly from FastAPI on Render over HTTPS. Only the backend connects to storage. The browser uses the API's demo flag to disable editing, and FastAPI independently blocks write requests.

## Verification · 22 December 2026

| Check | Observed result |
| --- | --- |
| Backend pytest | 15 passed, 1 skipped (no disposable PostgreSQL URL), 1 Starlette TestClient deprecation warning |
| Frontend | TypeScript, ESLint and the Next.js production build passed |
| Live Edge browser | All five routes loaded the demo and received five successful API responses each. No failed requests or page errors were recorded. |
| Responsive layouts | All five pages fit 1440, 390 and 320 CSS-pixel widths without horizontal page or navigation overflow in browser emulation. |
| Live write protection | POST, PUT, PATCH and DELETE returned 403 on each of four resources. Empty payloads and invalid item IDs prevented valid mutations. All four collection responses matched before and after. |

The earlier `ERR_BLOCKED_BY_CLIENT` did not recur. If it returns, inspect the failed request URL and blocking reason in DevTools Network and compare with a clean browser profile. Keep browser protections enabled.

## Local installation (Windows)

Tested with Node.js 22.17, npm 10 and Python 3.14.3. Use PowerShell with the repo at D:\DevTrack. Stop an existing instance with Ctrl+C in its terminal before reusing its ports.

For a fresh checkout, run the following once. Adjust the paths below if you clone elsewhere.

```powershell
git clone https://github.com/Elamukil001/DevTrack.git D:\DevTrack
```

Leave demo mode off for full local CRUD. No hosted credentials are needed.

### Terminal 1 — API

```powershell
Set-Location D:\DevTrack\backend
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Tables appear on startup. Open [Swagger](http://127.0.0.1:8000/docs) or [tasks JSON](http://127.0.0.1:8000/tasks).

### Terminal 2 — UI

```powershell
Set-Location D:\DevTrack\frontend
npm.cmd ci
npm.cmd run dev -- --hostname 127.0.0.1
```

Open [DevTrack](http://127.0.0.1:3000). Start with a project, then add tasks. Use each card's status menu to move it between columns. If loading fails, check the tasks JSON link and confirm both ports. Defaults work without environment files.

### Terminal 3 — optional sample data and tests

```powershell
Set-Location D:\DevTrack\backend
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.pytest_cache/devtrack-tests
```

The seed script uses the backend database settings directly. It skips populated databases. Refresh the page afterward. Tests use independent SQLite files. Reserve the specified temporary folder for Pytest because it clears that directory.

### Production build on localhost

Stop the frontend dev server first. Keep FastAPI running.

```powershell
Set-Location D:\DevTrack\frontend
npm.cmd run lint
npm.cmd run typecheck
npm.cmd run build
npm.cmd start -- --hostname 127.0.0.1
```

## API conventions

Each collection supports GET and POST. Append /{id} for GET, PUT and DELETE. PUT takes a complete form, including any optional fields you want to retain.

| Path | Main fields |
| --- | --- |
| /projects | name, description |
| /tasks | title, project_id, priority, deadline (YYYY-MM-DD or null), status |
| /snippets | title, language, code |
| /learning | technology, topic, hours, progress |

A linked project returns 409 on deletion. Move or remove its tasks first. Invalid input returns 422 and missing records return 404.

## Configuration

For overrides, copy frontend/.env.example to frontend/.env.local and backend/.env.example to backend/.env. Restart development servers after changes. Never commit these copies.

| Setting | Where | Value |
| --- | --- | --- |
| NEXT_PUBLIC_API_URL | Frontend | Public API origin without a path. Defaults to http://127.0.0.1:8000. Next.js embeds it at build time. |
| CORS_ORIGINS | Backend | Comma-separated UI origins including scheme and port. Defaults to localhost and 127.0.0.1 on port 3000 over HTTP. |
| DATABASE_URL | Backend only | Unset uses backend/devtrack.db. A PostgreSQL connection string selects psycopg. Keep credentials private. |
| DEMO_MODE | Backend only | Defaults to `false` for local CRUD. Set `true` for read-only mode. Render requires true and a database URL. |

For a local demo, set `DEMO_MODE=true` in backend/.env and leave DATABASE_URL unset. Restart the API. SQLite demo data lives in memory and never reads the local file. PostgreSQL uses the dedicated `devtrack_demo` schema. Startup seeds empty tables together in one transaction. All records in that schema are public. Use a fresh dedicated database and one worker. Existing records persist, so relative dates in the chart age over time.

GET /health reports process status and the demo flag without querying the database. The UI uses this flag to disable changes. The API rejects methods other than GET, HEAD and OPTIONS with HTTP 403 in demo mode. CORS controls browser access only. There is no authentication. Keep writable development servers on loopback and keep secrets out of snippets.

## Continuous integration

[GitHub Actions](https://github.com/Elamukil001/DevTrack/actions) runs backend and frontend checks on pushes and pull requests. The backend job uses a disposable PostgreSQL 16 service. For local PostgreSQL testing, set TEST_POSTGRES_URL only to a disposable test database. The test creates a schema and seeds sample records.

## Public deployment

1. In [Neon](https://neon.com/docs/connect/connect-from-any-app) create a new project near the API region. Open **Connect**, select the new database and owner role, disable pooling and copy the direct PostgreSQL URL including TLS parameters. Keep it only in Render's secret environment settings. SQLAlchemy selects psycopg 3 automatically. The role needs permission to create a schema and tables.
2. In [Render](https://render.com/docs/deploy-fastapi) choose **New > Web Service**, connect the GitHub repo, select main, Python 3 and root `backend`. Set Python version via `PYTHON_VERSION=3.14.3`. Build with `python -m pip install -r requirements.txt`. Start with `python -m uvicorn main:app --host 0.0.0.0 --port $PORT`. Set the [health check](https://render.com/docs/health-checks) to `/health`. Set `DEMO_MODE=true` and `DATABASE_URL` to the Neon URL. Set `CORS_ORIGINS` to the planned HTTPS frontend origin or temporarily `https://example.invalid`. Deploy and check that /health returns `{"status":"ok","demo":true}` and /projects returns two examples.
3. In [Vercel](https://vercel.com/docs/monorepos) import the same repository. Choose root `frontend`, Next.js, Node 22.x and default build and output settings. Set Production `NEXT_PUBLIC_API_URL` to the HTTPS Render origin without a path. Deploy and copy the stable production origin. [Public variables](https://nextjs.org/docs/app/guides/environment-variables) are included in browser code at build time. Redeploy after changing this URL.
4. Update Render CORS_ORIGINS to the exact Vercel origin including https and no path. Save and redeploy. Verify the read-only label on every page, disabled add/edit/delete and task status controls, working filters and snippet copy. After confirming demo mode, check that POST /projects with an empty JSON object returns 403. Check /tasks after restarting the API to verify database access.

There are no automatic schema migrations. Startup creates missing tables only. Back up persistent databases before schema changes. Completion history reflects the latest completion of currently completed tasks.
