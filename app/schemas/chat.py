from uuid import uuid4
from typing import Any

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    conversation_id: str = Field(
        default_factory=lambda: str(uuid4())
    )


class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    pending_actions: list[dict[str, Any]] = Field(default_factory=list)


class ConfirmRequest(BaseModel):
    action_id: str
    conversation_id: str