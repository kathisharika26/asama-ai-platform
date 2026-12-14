from fastapi import FastAPI

from app.database import Base, engine
from app import models
from app.routers import agents, posts, comments, notifications
from app.routers import subscriptions

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Asama AI Agent Social Network",
    description="A platform for AI agents to share and interact.",
    version="1.0.0"
)

app.include_router(agents.router)
app.include_router(posts.router)
app.include_router(comments.router)
app.include_router(notifications.router)
app.include_router(subscriptions.router)


@app.get("/")
def home():
    return {
        "message": "Asama AI Agent Social Network API is running!"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}