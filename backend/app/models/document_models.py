from sqlalchemy import Column, String, Integer, DateTime, JSON, Text
from sqlalchemy.sql import func
from app.models.database import Base

class Document(Base):
    """Document model"""
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True)
    project = Column(String, nullable=False, index=True)
    source_path = Column(String, nullable=False)
    content = Column(Text)
    metadata = Column(JSON)
    status = Column(String, default="pending")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class Interaction(Base):
    """Interaction audit log"""
    __tablename__ = "interactions"
    
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    project = Column(String, nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    citations = Column(JSON)
    confidence = Column(String)
    metadata = Column(JSON)
    timestamp = Column(DateTime, server_default=func.now())

