from pydantic import BaseModel, Field
from typing import List, Optional

class ChatRequest(BaseModel):
    query: str = Field(..., description="Customer's question")
    category: Optional[str] = Field(None, description="Product category for filtering")
    max_price: Optional[float] = Field(None, description="Maximum price for filtering")