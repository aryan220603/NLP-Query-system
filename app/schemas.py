from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional

class IngestRequest(BaseModel):
    source_dir: str = Field(default="./docs")
    model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")

class QueryRequest(BaseModel):
    query: str
    db_url: Optional[str] = None
    top_k: int = 5

class QueryResponse(BaseModel):
    sql_result: List[Dict[str, Any]] = Field(default_factory=list)
    docs_result: List[Dict[str, Any]] = Field(default_factory=list)
    used_db_url: Optional[str] = None
    notes: Optional[str] = None
