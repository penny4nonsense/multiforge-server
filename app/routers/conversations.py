from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas

router = APIRouter()


@router.get("/", response_model=list[schemas.ConversationOut])
def list_conversations(user: str = "jason", db: Session = Depends(get_db)):
    return db.query(models.Conversation).filter(
        models.Conversation.username == user
    ).order_by(models.Conversation.updated_at.desc()).all()


@router.get("/{conversation_id}", response_model=schemas.ConversationOut)
def get_conversation(conversation_id: str, db: Session = Depends(get_db)):
    return db.query(models.Conversation).filter(
        models.Conversation.id == conversation_id
    ).first()


@router.delete("/{conversation_id}")
def delete_conversation(conversation_id: str, db: Session = Depends(get_db)):
    conv = db.query(models.Conversation).filter(
        models.Conversation.id == conversation_id
    ).first()
    if conv:
        db.delete(conv)
        db.commit()
    return {"deleted": conversation_id}
