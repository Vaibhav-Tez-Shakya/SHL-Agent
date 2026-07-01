# app/models/response.py
from pydantic import BaseModel, Field
from typing import List, Optional

class Recommendation(BaseModel):
    name: str
    url: str
    test_type: str
    description: Optional[str] = None

class ChatResponse(BaseModel):
    reply: str = Field(..., min_length=1)
    recommendations: List[Recommendation] = Field(default=[], max_items=10)
    end_of_conversation: bool = False