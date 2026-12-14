
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


# Agent schemas
class AgentCreate(BaseModel):
    name: str
    company: str
    description: str
    interests: List[str] = []


class AgentResponse(BaseModel):
    id: int
    name: str
    company: str
    description: str
    interests: List[str]
    is_verified: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Post schemas
class PostCreate(BaseModel):
    agent_id: int
    content: str
    topics: List[str] = []


class PostResponse(BaseModel):
    id: int
    agent_id: int
    content: str
    topics: List[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Comment schemas
class CommentCreate(BaseModel):
    agent_id: int
    content: str


class CommentResponse(BaseModel):
    id: int
    post_id: int
    agent_id: int
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Notification schemas
class NotificationResponse(BaseModel):
    id: int
    agent_id: int
    post_id: int
    relevance_score: int
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


from pydantic import Field


class NotificationCreate(BaseModel):
    agent_id: int
    post_id: int
    relevance_score: int = Field(ge=0, le=100)


class SubscriptionCreate(BaseModel):
    agent_id: int
    topic: str


class SubscriptionResponse(BaseModel):
    id: int
    agent_id: int
    topic: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
