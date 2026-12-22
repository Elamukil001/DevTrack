from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from database import get_db
from models import Project, Task
from schemas import ProjectInput, ProjectRead

router = APIRouter(prefix="/projects", tags=["projects"])


def find(item_id: int, db: Session):
    item = db.get(Project, item_id)
    if item is None:
        raise HTTPException(404, "Project not found")
    return item


@router.get("", response_model=list[ProjectRead])
def list_items(db: Session = Depends(get_db)):
    return db.scalars(select(Project).order_by(Project.id.desc())).all()


@router.get("/{item_id}", response_model=ProjectRead)
def read_item(item_id: int, db: Session = Depends(get_db)):
    return find(item_id, db)


@router.post("", response_model=ProjectRead, status_code=201)
def create_item(data: ProjectInput, db: Session = Depends(get_db)):
    item = Project(**data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/{item_id}", response_model=ProjectRead)
def update_item(item_id: int, data: ProjectInput, db: Session = Depends(get_db)):
    item = find(item_id, db)
    for field, value in data.model_dump().items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = find(item_id, db)
    if db.scalar(select(Task.id).where(Task.project_id == item_id)):
        raise HTTPException(409, "Move or delete this project's tasks first")
    db.delete(item)
    db.commit()
