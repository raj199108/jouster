from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

Base = declarative_base()

class TextAnalysis(Base):
    """
    SQLAlchemy model for storing text analysis results.
    
    This table stores the input text along with extracted insights including
    topics, summary, and sentiment analysis results.
    """
    __tablename__ = "text_analysis"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    title = Column(String(500), nullable=False, index=True)
    input_text = Column(Text, nullable=False)
    topics = Column(JSON, nullable=True)  # Store topics as JSON array
    keywords = Column(JSON, nullable=True)  # Store keywords as JSON array
    summary = Column(Text, nullable=True)
    sentiment = Column(String(50), nullable=True)  # e.g., 'positive', 'negative', 'neutral'
    sentiment_score = Column(Float, nullable=True)  # Store confidence score as string
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<TextAnalysis(id={self.id}, title='{self.title}', sentiment='{self.sentiment}')>"
    
    def to_dict(self):
        """Convert model instance to dictionary for JSON serialization."""
        return {
            'id': str(self.id),  # Convert UUID to string for JSON serialization
            'title': self.title,
            'input_text': self.input_text,
            'topics': self.topics,
            'keywords': self.keywords,
            'summary': self.summary,
            'sentiment': self.sentiment,
            'sentiment_score': self.sentiment_score,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
