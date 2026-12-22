# Learn DevTrack by tracing one change

Run the servers from [README.md](README.md). Keep the browser Network tab open and filter to Fetch/XHR. Put Swagger beside it. Try predicting the request and the UI change before every click.

## Architecture and study order

1. Read frontend/types/index.ts. Compare Task with the JSON returned by GET /tasks. Notice how a nullable deadline differs from an optional property.
2. Read frontend/app/layout.tsx and app/tasks/page.tsx. The layout wraps all pages. A folder under app becomes a URL segment when it has a page.tsx. The root page handles / and tasks/page.tsx handles /tasks. Next Link navigates between routes.
3. Follow the page prop into components/Workspace.tsx. The client boundary enables hooks, browser events and clipboard access. Tailwind utilities handle grids and spacing. app/globals.css defines shared controls and breakpoints.
4. Open components/Editor.tsx. The dialog uses uncontrolled inputs with default values. FormData reads their current values at submit. Compare these with the controlled search box whose value comes from React state.
5. Read lib/api.ts. The request helper handles HTTP methods, JSON and error messages. loadData fetches all collections concurrently. There are no Next.js API handlers.
6. Switch to backend/main.py. Follow the tasks router registration into routers/tasks.py. Compare schemas.py for the public contract with models.py for the stored columns.
7. Read database.py and tests/test_api.py together. Look for the session dependency and its test override.
8. Finish with Dashboard.tsx. Trace a single completed task through filter, the summary card, the seven daily bars and the status donut. Check seed.py for sample records.

## React and routing

The page components can render on the server. Workspace runs interactive logic in the browser. useState retains data, search, filters, errors and the open editor between renders. Updating state schedules a render. Filtered lists are computed from current state, so they need no separate synchronization.

useEffect calls loadData after mounting. Cleanup marks pending results inactive so they cannot update an unmounted workspace. Development checks can repeat an effect, so writes belong in explicit event handlers. Editor uses useRef to access the native dialog and showModal after mounting. Each list uses a database ID as its React key so changing order preserves identity.

## Configuration and dashboard calculations

Follow NEXT_PUBLIC_API_URL from the frontend environment into lib/api.ts. It becomes public during the build. CORS_ORIGINS controls permitted browser origins on the server. DATABASE_URL stays on the server. Leave it unset for the SQLite exercise below. The PostgreSQL option uses the same SQLAlchemy models. See [deployment settings](README.md#configuration).

Workspace counts Done tasks per project and uses the task count as the progress maximum. Empty projects show zero. Dashboard adds hours across learning records and rounds the displayed total to two decimals. Topic percentages come from the user and are validated from 0 through 100. They are independent of hours. Compare two entries of 1.25 and 2.5 hours against the expected 3.75 hours. Reopening a completed task clears its date and removes it from the seven-day chart.

## FastAPI and SQL

A router prefix plus a decorator determines the path and method. For example, @router.put("/{item_id}") under /tasks accepts an integer path parameter and a TaskInput JSON body. Pydantic converts ISO dates and checks string lengths, priority and status. Try an invalid priority in Swagger and inspect detail in the 422 response. Checking whether a project exists requires a database lookup. A response model describes the data sent back, including generated fields.

SQLite stores tables in one file. Project.id identifies one row. Task.project_id references it. The connection listener enables SQLite foreign keys for each application connection. SQLAlchemy maps Python instances to rows. A Session tracks changes. commit makes them durable, refresh reads back database values, and leaving the session context releases resources. create_all creates missing tables. Existing columns require a migration or a planned rebuild.

From D:\DevTrack\backend, inspect the same data with Python's built-in SQLite shell.

```powershell
.\.venv\Scripts\python.exe -m sqlite3 devtrack.db
```

```sql
SELECT p.name, COUNT(t.id) AS total,
       SUM(CASE WHEN t.status = 'Done' THEN 1 ELSE 0 END) AS done
FROM projects AS p
LEFT JOIN tasks AS t ON t.project_id = p.id
GROUP BY p.id, p.name;
```

LEFT JOIN keeps empty projects. COUNT(t.id) skips their null task IDs. Compare the output with the Projects page. Enter .quit to leave the shell.

## Complete Add Task workflow

1. Create a project. Look up its ID using GET /projects. Open /tasks and click Add task.
2. Workspace calls open and stores the tasks resource with no existing item. React mounts Editor and the dialog displays project names with IDs as option values.
3. Enter a title, project, priority, status and optional deadline. Submit prevents a normal page navigation. FormData initially returns strings. Editor converts the project ID to a number and an empty date to null.
4. Workspace calls change, disables duplicate saves and invokes save without an ID. The API helper sends POST /tasks with Content-Type application/json. For example, if project 1 exists, try this body in Swagger.

```json
{"title":"Write a regression test","project_id":1,"priority":"High","status":"To do","deadline":null}
```

5. The browser may send OPTIONS first because ports 3000 and 8000 are different origins. CORS middleware permits the configured UI origin.
6. FastAPI resolves get_db and validates TaskInput. Invalid bodies produce 422 before the handler runs. create_item checks the project and builds Task from model_dump(). A task created as Done gets today's completion date.
7. db.add registers the instance. commit issues an INSERT and commits the transaction. refresh reads the stored row. TaskRead includes the assigned ID and completed_on. FastAPI sends 201 with JSON.
8. On success the dialog closes and refresh fetches the collections again. setData triggers a render. The board selects the matching status column. Opening the dashboard shows updated totals. On a rejected write the dialog stays open with the error.
9. Change the status menu to Done. Inspect PUT /tasks/{id} and the completion date. Reload the browser to confirm persistence. Delete the task and inspect the empty 204 response.

## 20 interview questions and answers

1. **How is /learning routed?** Next resolves app/learning/page.tsx inside the shared root layout.
2. **Why mark Workspace as a client component?** It uses hooks and browser event handlers.
3. **What does TypeScript protect here?** It checks code against declared shapes during development and builds. Network JSON still needs runtime validation at trust boundaries.
4. **Why keep the task filter in state?** A new selection must trigger a render with different columns.
5. **Why avoid storing a separate completed count?** Deriving it from tasks prevents stale totals after edits.
6. **Why use IDs as keys?** Titles can repeat or change. IDs remain stable while items move.
7. **Why use Promise.all?** The four reads are independent. Running them together reduces waiting, though a single failure rejects the group.
8. **Why check response.ok?** Fetch resolves even for HTTP errors such as 404.
9. **Why skip JSON parsing on deletion?** A successful 204 response has no body.
10. **What distinguishes POST from PUT here?** POST allocates an ID. PUT replaces editable values on an existing row.
11. **How does a bad status fail?** Pydantic checks the Literal choices and FastAPI returns 422.
12. **Why separate TaskInput and TaskRead?** Clients supply editable values. The server owns the ID and completion date.
13. **What does Depends(get_db) provide?** A request-scoped SQLAlchemy session with cleanup.
14. **Why return 409 when deleting a populated project?** Existing task references conflict with deletion. The user can reassign them first.
15. **What does a foreign key enforce?** A task must reference an existing project when SQLite foreign keys are enabled.
16. **How does the chart handle a reopened task?** The API clears completed_on and the task leaves the completion count.
17. **Why preserve whitespace in code?** Stripping leading spaces could break Python indentation.
18. **How do tests avoid the real database?** The fixture overrides get_db with sessions bound to a temporary SQLite file.
19. **Does CORS protect the database from local scripts?** No. It controls browser cross-origin access. This app has no authentication.
20. **What would become slow with many tasks?** Loading all rows after every write. Server-side aggregation and paginated reads would reduce transferred data.

## 10 practical exercises

1. Add a project filter to the board. Verify it combines with status selection.
2. Highlight overdue open tasks. Check yesterday, today and a missing deadline.
3. Add a fourth priority across the schema, TypeScript type, form and styles. Test invalid values.
4. Add GET /tasks?project_id=1 with a SQLAlchemy where clause. Compare it with client filtering.
5. Add a test that reopens a completed task and checks completed_on is null.
6. Add a project detail route at app/projects/[id]/page.tsx and link each card to it.
7. Show a study-hours chart grouped by technology. Test two topics sharing a technology.
8. Add a language dropdown to snippets and combine it with text search.
9. Implement an aggregate endpoint using the LEFT JOIN above. Verify a project with zero tasks.
10. Add a task status history table. Record transitions in the same transaction as task updates and build a chart that retains earlier completions.
