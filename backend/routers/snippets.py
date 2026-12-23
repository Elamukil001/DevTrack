from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from auth import workspace
from models import Snippet
from schemas import SnippetInput, SnippetRead

router = APIRouter(prefix="/snippets", tags=["snippets"])


def find(item_id: int, db: Session):
    item = db.scalar(select(Snippet).where(Snippet.id == item_id, Snippet.owner_id == db.info["owner"]))
    if item is None:
        raise HTTPException(404, "Snippet not found")
    return item


@router.get("", response_model=list[SnippetRead])
def list_items(db: Session = Depends(workspace)):
    return db.scalars(select(Snippet).where(Snippet.owner_id == db.info["owner"]).order_by(Snippet.id.desc())).all()


@router.get("/{item_id}", response_model=SnippetRead)
def read_item(item_id: int, db: Session = Depends(workspace)):
    return find(item_id, db)


@router.post("", response_model=SnippetRead, status_code=201)
def create_item(data: SnippetInput, db: Session = Depends(workspace)):
    item = Snippet(owner_id=db.info["owner"], **data.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/{item_id}", response_model=SnippetRead)
def update_item(item_id: int, data: SnippetInput, db: Session = Depends(workspace)):
    item = find(item_id, db)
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
