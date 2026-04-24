from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class AgentBase(BaseModel):
    name: str
    description: str
    type: str
    model: str
    config: Dict[str, Any]

class AgentCreate(AgentBase):
    pass

class AgentUpdate(AgentBase):
    name: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    model: Optional[str] = None
    config: Optional[Dict[str, Any]] = None

class Agent(AgentBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True