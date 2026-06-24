from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas

router = APIRouter()


@router.get("/", response_model=list[schemas.MemoryOut])
def list_memories(user: str = "jason", db: Session = Depends(get_db)):
    return db.query(models.Memory).filter(
        models.Memory.confirmed == True,
        models.Memory.username == user
    ).order_by(models.Memory.created_at.desc()).all()


@router.post("/confirm")
def confirm_memories(request: schemas.ConfirmMemoryRequest, user: str = "jason", db: Session = Depends(get_db)):
    saved = []
    for proposal in request.proposals:
        memory = models.Memory(
            type=proposal.type,
            category=proposal.category,
            content=proposal.content,
            confirmed=True,
            username=user,
        )
        db.add(memory)
        saved.append(memory)
    db.commit()
    return {"saved": len(saved)}


@router.delete("/{memory_id}")
def delete_memory(memory_id: str, db: Session = Depends(get_db)):
    memory = db.query(models.Memory).filter(
        models.Memory.id == memory_id
    ).first()
    if memory:
        db.delete(memory)
        db.commit()
    return {"deleted": memory_id}
