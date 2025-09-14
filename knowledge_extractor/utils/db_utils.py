from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text, cast, String, or_, and_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select
from typing import List, Optional, Dict, Any, Union
import uuid
from contextlib import asynccontextmanager
import asyncio

from configuration.config import DATABASE_URL, logger
from models.db_models import Base, TextAnalysis


class DBUtils:
    """
    Unified async database class for handling PostgreSQL operations using SQLAlchemy.
    Provides database management and CRUD operations for text analysis data.
    """
    
    def __init__(self):
        self.engine = create_async_engine(
            DATABASE_URL,
            pool_pre_ping=True,
            pool_recycle=300,
            echo=False  # Set to True for SQL query logging
        )
        self.AsyncSessionLocal = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    
    @asynccontextmanager
    async def get_session(self):
        """Async context manager for database sessions."""
        async with self.AsyncSessionLocal() as session:
            try:
                yield session
                await session.commit()
            except Exception as e:
                await session.rollback()
                logger.error(f"Database session error: {str(e)}")
                raise
            finally:
                await session.close()
    
    async def test_connection(self) -> bool:
        """Test database connection."""
        try:
            async with self.engine.begin() as connection:
                await connection.execute(text("SELECT 1"))
            logger.info("Database connection successful")
            return True
        except SQLAlchemyError as e:
            logger.error(f"Database connection failed: {str(e)}")
            return False
    
    # CRUD Operations for TextAnalysis
    async def create(self, title: str, input_text: str, topics: Optional[List[str]] = None, 
                    keywords: Optional[List[str]] = None, summary: Optional[str] = None, 
                    sentiment: Optional[str] = None, sentiment_score: Optional[str] = None) -> Optional[TextAnalysis]:
        """
        Create a new text analysis record.
        
        Args:
            title: Title of the text analysis
            input_text: The original input text
            topics: List of extracted topics
            keywords: List of extracted keywords
            summary: Generated summary
            sentiment: Sentiment classification (positive/negative/neutral)
            sentiment_score: Confidence score for sentiment
            
        Returns:
            Created TextAnalysis object or None if failed
        """
        try:
            async with self.get_session() as session:
                text_analysis = TextAnalysis(
                    title=title,
                    input_text=input_text,
                    topics=topics,
                    keywords=keywords,
                    summary=summary,
                    sentiment=sentiment,
                    sentiment_score=sentiment_score
                )
                session.add(text_analysis)
                await session.flush()  # To get the ID
                await session.refresh(text_analysis)
                # Commit is handled automatically by get_session() context manager
                session.expunge(text_analysis)  # Detach from session
                logger.info(f"Created text analysis record with ID: {text_analysis.id}")
                return text_analysis
        except SQLAlchemyError as e:
            logger.error(f"Error creating text analysis record: {str(e)}")
            return None
    
    async def get_by_id(self, analysis_id: Union[str, uuid.UUID]) -> Optional[TextAnalysis]:
        """Get text analysis record by ID."""
        try:
            # Convert string to UUID if needed
            if isinstance(analysis_id, str):
                analysis_id = uuid.UUID(analysis_id)
                
            async with self.get_session() as session:
                stmt = select(TextAnalysis).where(TextAnalysis.id == analysis_id)
                result = await session.execute(stmt)
                record = result.scalar_one_or_none()
                if record:
                    session.expunge(record)
                return record
        except (SQLAlchemyError, ValueError) as e:
            logger.error(f"Error fetching text analysis by ID {analysis_id}: {str(e)}")
            return None
    
    async def get_all(self, limit: int = 100, offset: int = 0) -> List[TextAnalysis]:
        """Get all text analysis records with pagination."""
        try:
            async with self.get_session() as session:
                stmt = select(TextAnalysis)\
                    .order_by(TextAnalysis.created_at.desc())\
                    .offset(offset)\
                    .limit(limit)
                result = await session.execute(stmt)
                return result.scalars().all()
        except SQLAlchemyError as e:
            logger.error(f"Error fetching text analysis records: {str(e)}")
            return []
    
    async def get_by_title(self, title: str) -> List[TextAnalysis]:
        """Get text analysis records by title (partial match)."""
        try:
            async with self.get_session() as session:
                stmt = select(TextAnalysis)\
                    .where(TextAnalysis.title.ilike(f"%{title}%"))\
                    .order_by(TextAnalysis.created_at.desc())
                result = await session.execute(stmt)
                return result.scalars().all()
        except SQLAlchemyError as e:
            logger.error(f"Error fetching text analysis by title '{title}': {str(e)}")
            return []
    
    async def get_by_sentiment(self, sentiment: str) -> List[TextAnalysis]:
        """Get text analysis records by sentiment."""
        try:
            async with self.get_session() as session:
                stmt = select(TextAnalysis)\
                    .where(TextAnalysis.sentiment == sentiment)\
                    .order_by(TextAnalysis.created_at.desc())
                result = await session.execute(stmt)
                return result.scalars().all()
        except SQLAlchemyError as e:
            logger.error(f"Error fetching text analysis by sentiment '{sentiment}': {str(e)}")
            return []
    
    async def search_by_topic_or_keyword(self, topic: Optional[str] = None, keyword: Optional[str] = None) -> List[TextAnalysis]:
        """
        Search text analysis records by topic or keyword.
        
        Args:
            topic: Topic to search for in the topics JSON array
            keyword: Keyword to search for in title, summary, or input_text
            
        Returns:
            List of matching TextAnalysis records
        """
        try:
            async with self.get_session() as session:
                stmt = select(TextAnalysis)
                
                # Build search conditions
                conditions = []
                
                if topic:
                    # Search in topics JSON array using PostgreSQL JSON operators
                    # Convert JSON to text and search for partial matches in the topic
                    # This allows matching "AI" with "Artificial Intelligence", "tech" with "Technology", etc.
                    conditions.append(cast(TextAnalysis.topics, String).ilike(f'%{topic}%'))
                
                if keyword:
                    # Search in title, summary, and input_text
                    keyword_pattern = f"%{keyword}%"
                    keyword_conditions = [
                        TextAnalysis.title.ilike(keyword_pattern),
                        TextAnalysis.summary.ilike(keyword_pattern),
                        TextAnalysis.input_text.ilike(keyword_pattern)
                    ]
                    # Use OR for keyword search across multiple fields
                    conditions.append(or_(*keyword_conditions))
                
                if conditions:
                    # Use AND if both topic and keyword are provided
                    if len(conditions) > 1:
                        stmt = stmt.where(and_(*conditions))
                    else:
                        stmt = stmt.where(conditions[0])
                
                stmt = stmt.order_by(TextAnalysis.created_at.desc())
                result = await session.execute(stmt)
                return result.scalars().all()
                
        except SQLAlchemyError as e:
            logger.error(f"Error searching text analysis by topic '{topic}' or keyword '{keyword}': {str(e)}")
            return []
    
    async def update(self, analysis_id: int, **kwargs) -> Optional[TextAnalysis]:
        """
        Update text analysis record.
        
        Args:
            analysis_id: ID of the record to update
            **kwargs: Fields to update (title, input_text, topics, summary, sentiment, sentiment_score)
            
        Returns:
            Updated TextAnalysis object or None if failed
        """
        try:
            async with self.get_session() as session:
                stmt = select(TextAnalysis).where(TextAnalysis.id == analysis_id)
                result = await session.execute(stmt)
                text_analysis = result.scalar_one_or_none()
                
                if not text_analysis:
                    logger.warning(f"Text analysis record with ID {analysis_id} not found")
                    return None
                
                # Update fields
                for field, value in kwargs.items():
                    if hasattr(text_analysis, field):
                        setattr(text_analysis, field, value)
                
                await session.flush()
                await session.refresh(text_analysis)
                logger.info(f"Updated text analysis record with ID: {analysis_id}")
                return text_analysis
        except SQLAlchemyError as e:
            logger.error(f"Error updating text analysis record {analysis_id}: {str(e)}")
            return None
    
    async def delete(self, analysis_id: int) -> bool:
        """
        Delete text analysis record by ID.
        
        Args:
            analysis_id: ID of the record to delete
            
        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            async with self.get_session() as session:
                stmt = select(TextAnalysis).where(TextAnalysis.id == analysis_id)
                result = await session.execute(stmt)
                text_analysis = result.scalar_one_or_none()
                
                if not text_analysis:
                    logger.warning(f"Text analysis record with ID {analysis_id} not found")
                    return False
                
                await session.delete(text_analysis)
                logger.info(f"Deleted text analysis record with ID: {analysis_id}")
                return True
        except SQLAlchemyError as e:
            logger.error(f"Error deleting text analysis record {analysis_id}: {str(e)}")
            return False
    
    async def count(self) -> int:
        """Get total count of text analysis records."""
        try:
            async with self.get_session() as session:
                stmt = select(TextAnalysis)
                result = await session.execute(stmt)
                return len(result.scalars().all())
        except SQLAlchemyError as e:
            logger.error(f"Error counting text analysis records: {str(e)}")
            return 0


# Global instance
db = DBUtils()


async def get_db_session():
    """Get database session for dependency injection."""
    async with db.get_session() as session:
        yield session