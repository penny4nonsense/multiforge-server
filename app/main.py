from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import chat, conversations, memories, images

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Multiforge Server",
    description="Backend API for the Multiforge agentic AI framework.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/chat", tags=["chat"])
app.include_router(conversations.router, prefix="/conversations", tags=["conversations"])
app.include_router(memories.router, prefix="/memories", tags=["memories"])
app.include_router(images.router, prefix="/images", tags=["images"])

@app.get("/health")
def health():
    return {"status": "ok"}
