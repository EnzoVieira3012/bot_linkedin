from pydantic import BaseModel
from typing import List, Optional

class PostRequest(BaseModel):
    topic: str
    extra_prompt: Optional[str] = None
    target: Optional[str] = "profile"

class PostResponse(BaseModel):
    text: str
    images: List[str]
    status: str
