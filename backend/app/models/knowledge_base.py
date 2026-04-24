from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class Document(BaseModel):
    id: str
    knowledge_base_id: str
    filename: str
    file_type: str
    file_size: int
    chunk_count: int
    created_at: datetime
    metadata: Dict[str, Any] = {}

    class Config:
        from_attributes = True

class KnowledgeBase(BaseModel):
    id: str
    name: str
    description: Optional[str]
    document_count: int
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any] = {}

    class Config:
        from_attributes = True

class KnowledgeBaseCreate(BaseModel):
    name: str
    description: Optional[str] = None

class SearchQuery(BaseModel):
    query: str
    knowledge_base_ids: List[str]
    top_k: int = 5
    filter_metadata: Optional[Dict[str, Any]] = None