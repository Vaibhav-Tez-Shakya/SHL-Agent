# app/models/request.py
from pydantic import BaseModel, Field, validator
from typing import List
from enum import Enum

class Role(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"

class Message(BaseModel):
    role: Role
    content: str
    
    @validator('content')
    def content_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("Message content cannot be empty")
        return v.strip()

class ChatRequest(BaseModel):
    messages: List[Message] = Field(..., min_items=1)
    
    @validator('messages')
    def validate_conversation(cls, messages):
        if messages and messages[0].role != Role.USER:
            raise ValueError("First message must be from user")
        
        for i in range(1, len(messages)):
            if messages[i].role == messages[i-1].role:
                raise ValueError("Messages must alternate roles")
        return messages