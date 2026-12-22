from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from database import get_db
from models import Study
from schemas import StudyInput, StudyRead

router = APIRouter(prefix="/learning", tags=["learning"])


def find(item_id: int, db: Session):
    item = db.get(Study, item_id)
    if item is None:
        raise HTTPException(404, "Study not found")
    return item


@router.get("", response_model=list[StudyRead])
def list_items(db: Session = Depends(get_db)):
    return db.scalars(select(Study).order_by(Study.id.desc())).all()


@router.get("/{item_id}", response_model=StudyRead)
def read_item(item_id: int, db: Session = Depends(get_db)):
    return find(item_id, db)


@router.post("", response_model=StudyRead, status_code=201)
def create_item(data: StudyInput, db: Session = Depends(get_db)):
    item = Study(**data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/{item_id}", response_model=StudyRead)
def update_item(item_id: int, data: StudyInput, db: Session = Depends(get_db)):
    item = find(item_id, db)
    for field, value in data.model_dump().items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = find(item_id, db)
    db.delete(item)
    db.commit()
