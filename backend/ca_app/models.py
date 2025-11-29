from pydantic import BaseModel
from typing import Dict, Any, Optional, List


class ChatRequest(BaseModel):
    message: str
    top_k: int = 5
    filters: Optional[Dict[str, Any]] = None


class RetrievedChunk(BaseModel):
    content: str
    metadata: dict


class ChatResponse(BaseModel):
    answer: str
    context: List[RetrievedChunk]


class IngestGithubRequest(BaseModel):
    repo_url: str
    repo_name: Optional[str] = None
