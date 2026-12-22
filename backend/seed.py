"""Fictional examples shared by local workspaces and the isolated demo."""
from datetime import date, timedelta
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import Project, Task, Study, Snippet


def seed(db: Session):
    if any(db.scalar(select(model.id).limit(1)) is not None
           for model in (Project, Task, Study, Snippet)):
        return False

    def add(model, **fields):
        row = model(**fields)
        db.add(row)
        db.flush()
        return row.id

    web = add(Project, name="Portfolio", description="Personal site and case studies")
    api_id = add(Project, name="Notes API", description="Searchable Markdown notebook")
    today = date.today()
    for i, title in enumerate(["Polish mobile navigation", "Add project screenshots", "Design search endpoint", "Test empty queries", "Write a case study"]):
        add(Task, project_id=api_id if i in (2, 3) else web, title=title,
            deadline=today + timedelta(days=i + 1),
            priority=["High", "Medium", "Low"][i % 3],
            status="In progress" if i < 2 else "To do")

    for i, title in enumerate(["Plan routes", "Build header", "Add icons", "Set up SQLite", "Define schemas", "Write fixtures", "Review colors", "Check contrast"]):
        add(Task, project_id=web if i < 3 or i > 5 else api_id,
            title=title, priority="Medium", status="Done",
            completed_on=today - timedelta(days=[6, 5, 5, 3, 3, 3, 1, 0][i]))

    add(Study, technology="React", topic="Custom hooks", hours=6, progress=75)
    add(Study, technology="SQL", topic="Joins", hours=4.5, progress=45)
    add(Study, technology="Python", topic="Type hints", hours=2, progress=90)
    add(Snippet, title="Open tasks", language="SQL",
        code="SELECT * FROM tasks WHERE status != 'Done';")
    add(Snippet, title="Unique tags", language="TypeScript",
        code="const unique = (tags: string[]) => [...new Set(tags)];")
    return True


if __name__ == "__main__":
    from database import Base, engine, DEMO_MODE
    if DEMO_MODE:
        raise SystemExit("Demo data is initialized by the API.")
    Base.metadata.create_all(engine)
    with Session(engine) as db, db.begin():
        created = seed(db)
    print("Sample workspace created." if created else "Seed skipped. Workspace contains data.")
