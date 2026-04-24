from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

class Message(BaseModel):
    id: str
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: datetime

    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    message: str

class ChatSession(BaseModel):
    id: str
    title: str
    agent_id: str
    user_id: str
    messages: List[Message]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ChatSessionCreate(BaseModel):
    agent_id: str
    title: Optional[str] = None