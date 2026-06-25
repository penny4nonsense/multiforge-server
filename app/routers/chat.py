from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from datetime import datetime, timezone
import uuid
from multiforge.agent import Agent
from multiforge.memory.pg_store import PostgresMemoryStore
from multiforge.tools.tavily import TavilySearch
from multiforge.tools.stackexchange import StackExchangeSearch
from multiforge.tools.semantic_scholar import SemanticScholarSearch
from multiforge.tools.wikipedia import WikipediaSearch
from multiforge.tools.code_interpreter import CodeInterpreter
from multiforge.tools.pdf_reader import PDFReader

_tools = [
    TavilySearch(),
    StackExchangeSearch(es_host="http://localhost:9200"),
    SemanticScholarSearch(),
    WikipediaSearch(),
    CodeInterpreter(),
    PDFReader(),
]

router = APIRouter()

_agents: dict[str, Agent] = {}
_stores: dict[str, PostgresMemoryStore] = {}

def _get_or_create_agent(conversation_id: str, user: str) -> Agent:
    if conversation_id not in _agents:
        if user not in _stores:
            _stores[user] = PostgresMemoryStore(user=user)
        _agents[conversation_id] = Agent(store=_stores[user], tools=_tools)
    return _agents[conversation_id]

def _generate_title(user_message: str) -> str:
    import anthropic
    client = anthropic.Anthropic()
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=20,
        messages=[{
            "role": "user",
            "content": f"Generate a short 4-6 word title for a conversation starting with: {user_message}\nReturn only the title, no punctuation."
        }]
    )
    return response.content[0].text.strip()

@router.post("/")
def chat(request: schemas.ChatRequest, db: Session = Depends(get_db)):
    if request.conversation_id:
        conv = db.query(models.Conversation).filter(
            models.Conversation.id == request.conversation_id
        ).first()
    else:
        conv = None

    if not conv:
        conv = models.Conversation(
            id=str(uuid.uuid4()),
            title=_generate_title(request.message),
            username=request.user,
        )
        db.add(conv)
        db.commit()
        db.refresh(conv)

    agent = _get_or_create_agent(conv.id, conv.username)

    if not agent.conversation_history:
        messages = db.query(models.Message).filter(
            models.Message.conversation_id == conv.id
        ).order_by(models.Message.created_at).all()
        agent.conversation_history = [
            {"role": m.role, "content": m.content} for m in messages
        ]

    reply, proposals, images = agent.chat_with_proposals(request.message)

    db.add(models.Message(
        conversation_id=conv.id,
        role="user",
        content=request.message,
    ))
    db.add(models.Message(
        conversation_id=conv.id,
        role="assistant",
        content=reply,
    ))
    conv.updated_at = datetime.now(timezone.utc)
    db.commit()

    return {
        "conversation_id": conv.id,
        "reply": reply,
        "images": images,
        "proposals": [
            {"type": p.type, "category": p.category, "content": p.content}
            for p in proposals
        ]
    }
