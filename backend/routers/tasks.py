from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from auth import workspace
from models import Task, Project
from schemas import TaskInput, TaskRead

router = APIRouter(prefix="/tasks", tags=["tasks"])


def find(item_id: int, db: Session):
    item = db.scalar(select(Task).where(Task.id == item_id, Task.owner_id == db.info["owner"]))
    if item is None:
        raise HTTPException(404, "Task not found")
    return item


@router.get("", response_model=list[TaskRead])
def list_items(db: Session = Depends(workspace)):
    return db.scalars(select(Task).where(Task.owner_id == db.info["owner"]).order_by(Task.id.desc())).all()


@router.get("/{item_id}", response_model=TaskRead)
def read_item(item_id: int, db: Session = Depends(workspace)):
    return find(item_id, db)


@router.post("", response_model=TaskRead, status_code=201)
def create_item(data: TaskInput, db: Session = Depends(workspace)):
    if not db.scalar(select(Project).where(Project.id == data.project_id, Project.owner_id == db.info["owner"])):
        raise HTTPException(422, "Choose an existing project")
    item = Task(owner_id=db.info["owner"], **data.model_dump())
    if data.status == "Done":
        item.completed_on = date.today()
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/{item_id}", response_model=TaskRead)
def update_item(item_id: int, data: TaskInput, db: Session = Depends(workspace)):
    item = find(item_id, db)
    if not db.scalar(select(Project).where(Project.id == data.project_id, Project.owner_id == db.info["owner"])):
        raise HTTPException(422, "Choose an existing project")
    if data.status != item.status:
        item.completed_on = date.today() if data.status == "Done" else None
    for field, value in data.model_dump().items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(workspace)):
    item = find(item_id, db)
    db.delete(item)
    db.commit()
