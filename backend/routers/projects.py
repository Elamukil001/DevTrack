from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from auth import workspace
from models import Project, Task
from schemas import ProjectInput, ProjectRead

router = APIRouter(prefix="/projects", tags=["projects"])


def find(item_id: int, db: Session):
    item = db.scalar(select(Project).where(Project.id == item_id, Project.owner_id == db.info["owner"]))
    if item is None:
        raise HTTPException(404, "Project not found")
    return item


@router.get("", response_model=list[ProjectRead])
def list_items(db: Session = Depends(workspace)):
    return db.scalars(select(Project).where(Project.owner_id == db.info["owner"]).order_by(Project.id.desc())).all()


@router.get("/{item_id}", response_model=ProjectRead)
def read_item(item_id: int, db: Session = Depends(workspace)):
    return find(item_id, db)


@router.post("", response_model=ProjectRead, status_code=201)
def create_item(data: ProjectInput, db: Session = Depends(workspace)):
    item = Project(owner_id=db.info["owner"], **data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/{item_id}", response_model=ProjectRead)
def update_item(item_id: int, data: ProjectInput, db: Session = Depends(workspace)):
    item = find(item_id, db)
    for field, value in data.model_dump().items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(workspace)):
    item = find(item_id, db)
    if db.scalar(select(Task.id).where(Task.project_id == item_id, Task.owner_id == db.info["owner"])):
        raise HTTPException(409, "Move or delete this project's tasks first")
    db.delete(item)
    db.commit()
