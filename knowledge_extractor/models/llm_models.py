from pydantic import BaseModel, Field
from typing import List, Literal


class TextMetadata(BaseModel):
    """Structured metadata extracted from text"""
    
    title: str = Field(description="Main title or concise descriptive title for the text")
    topics: List[str] = Field(description="3 key topics from the text")
    sentiment: Literal["positive", "neutral", "negative"] = Field(description="Overall sentiment of the text")
    sentiment_score: float = Field(description="Probability of the sentiment of the text from 0 to 1")
    summary: str = Field(description="2-3 sentence summary of main points of the text")