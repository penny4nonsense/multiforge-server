from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class MessageOut(BaseModel):
    id: str
    role: str
    content: str
    images: list[str] = []
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationOut(BaseModel):
    id: str
    title: Optional[str]
    username: str
    created_at: datetime
    updated_at: datetime
    messages: list[MessageOut] = []

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str
    user: str = "jason"

class MemoryOut(BaseModel):
    id: str
    username: str
    type: str
    category: str
    content: str
    confirmed: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MemoryProposal(BaseModel):
    type: str
    category: str
    content: str


class ConfirmMemoryRequest(BaseModel):
    proposals: list[MemoryProposal]
