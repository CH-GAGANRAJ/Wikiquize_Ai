from sqlalchemy import Column, Integer, String, JSON, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class Quiz(Base):
    """
    The Quiz model stores the scraped Wikipedia metadata and the 
    LLM-generated quiz content.
    """
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    
    # data from scraping
    url = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    summary = Column(Text)
    # Quiz data
    sections = Column(JSON, default=[]) 
    key_entities = Column(JSON, default={})
    quiz_data = Column(JSON, nullable=False)
    related_topics = Column(JSON, default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<Quiz(title='{self.title}', url='{self.url}')>"