# DevTrack 2.0


[Live demo](https://dev-track-mocha.vercel.app/) · [API health](https://devtrack-qqyc.onrender.com/health) · [API reference](https://devtrack-qqyc.onrender.com/docs) · [GitHub](https://github.com/Elamukil001/DevTrack)

A multi-user productivity workspace for tracking software projects, reusable code and study goals. Local development is free and requires no cloud account. See the [study guide](LEARNING_GUIDE.md) for a walkthrough, interview questions and exercises.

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

## Local setup

Use Python 3.14 and Node 22. From the repository root in PowerShell, use an empty development directory for database files or back up backend/devtrack.db before migrating. Check shell and .env settings privately first. Never point local tests at a live database.

```powershell
Set-Location backend
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
$env:DEMO_MODE="false"
$env:DATABASE_URL="sqlite:///devtrack.db"
.venv/Scripts/python -m alembic upgrade head
.venv/Scripts/python -m uvicorn main:app --reload
```

In another terminal run `cd frontend`, `npm ci` and `npm run dev`. Open http://localhost:3000. Guests see fictional data from a separate in-memory SQLite database. Register at /signup or return via /login. New accounts start empty. The previous seed command is unnecessary.

## Configuration

| Scope | Setting | Value |
| --- | --- | --- |
| Render backend | DEMO_MODE | Explicit false for accounts plus guests, true for guest-only operation |
| Render backend | DATABASE_URL | Private Neon PostgreSQL connection string with TLS. Use the direct endpoint for migrations |
| Render platform | RENDER | Platform marker enables startup checks, TLS and Secure cookies |
| Vercel frontend | API_URL | HTTPS Render origin without a path or credentials. Rebuild after changes. Local default http://127.0.0.1:8000 |

NEXT_PUBLIC_API_URL is a legacy fallback. Remove stale values. Never place credentials in frontend settings or commit .env files. No signing secret is required. Sessions use random opaque cookies and server-side digests.

## API and account boundaries

Next.js forwards /api/* to FastAPI. POST /auth/signup and /auth/login take email and password (15 to 256 characters). GET /auth/me reports the current account and demo-only flag. POST /auth/logout revokes the session. Cookies are HttpOnly, SameSite=Lax and expire after 24 hours. All writes require X-DevTrack set to 1. Keep cross-origin access disabled. See [OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) and [CSRF guidance](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

Use GET and POST on /projects, /tasks, /snippets and /learning. Append /{id} for GET, PUT and DELETE. Foreign records return 404. Invalid task projects return 422. Move tasks before deleting their project. Guest reads never query account tables for records. GET /health reports deployment mode.

Login and signup share rolling per-minute limits of 6 per email, 30 per observed client address and 120 total. Counters reset on restart and apply per process. Proxies can share an address. Run one worker and verify proxy behavior before opening registration. Email ownership verification and password recovery are outside this release.

## Verification

In backend run `python -m pytest -q` with the virtual environment active and local defaults. Tests use temporary SQLite files. GitHub Actions additionally runs Alembic against its disposable PostgreSQL service. In frontend run `npm run typecheck`, `npm run lint` and `npm run build`.

## Migration and deployment after approval

1. Use free tiers. Rehearse against a disposable PostgreSQL database with the legacy schema and fictional rows. Set DATABASE_URL privately in a dedicated shell. From backend run `python -m alembic upgrade head`, `python -m alembic current`, `python -m alembic check`. Verify row counts and relationships. Before creating accounts rehearse `python -m alembic downgrade 001` then upgrade again. Test two accounts, foreign IDs and guest access. Stop on any difference.
2. Back up the production database and verify restoration in isolation. Pause writes. Confirm the intended database and public schema privately. Run the same upgrade and checks once from a trusted environment. Startup never migrates persistent tables. Revision 001 adopts original tables or creates missing ones. Revision 002 adds users, sessions and nullable owner references. The old devtrack_demo schema stays untouched.
3. Legacy rows remain private with NULL owner_id. For a verified single-owner import, have the operator confirm the account ID independently and review each legacy row. In one transaction assign only the approved NULL-owner rows in projects, tasks, snippets and learning to that ID. Check that tasks and projects share owners before committing. Never assign by signup order or unverified email. Keep ambiguous rows unassigned.
4. Configure Render with root backend, build `pip install -r requirements.txt`, start `uvicorn main:app --host 0.0.0.0 --port $PORT --workers 1` and health path /health. Start in demo-only mode. Configure Vercel with root frontend, Next.js defaults and API_URL. Switch Render to false after migration checks. Verify Secure cookie forwarding, logout, guest write rejection and two-account isolation through the actual frontend.
5. For rollback switch DEMO_MODE to true immediately and keep the migrated database intact. Revert the frontend and backend together in read-only mode. Never expose the old writable server. Downgrade to 001 only with a verified backup and zero accounts. With accounts, preserve a current snapshot, restore the pre-upgrade backup separately and reconcile later writes before cutover. Never drop the legacy tables.
