from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class ConfidenceLevel(str, Enum):
    VERIFIED = "verified"
    DIRECTIONAL = "directional"
    ASSUMPTION = "assumption"
    UNKNOWN = "unknown"

class Citation(BaseModel):
    """Citation for a claim"""
    path: str
    anchor: str
    excerpt: Optional[str] = None
    
    class Config:
        from_attributes = True

class ProjectInfo(BaseModel):
    """Project information"""
    id: str
    name: str
    description: str
    status: str
    access_level: Optional[str] = "standard"

class ProjectCatalog(BaseModel):
    """Catalog of available projects"""
    projects: List[ProjectInfo]
    last_updated: datetime = Field(default_factory=datetime.utcnow)

class InvestorMessage(BaseModel):
    """Investor message schema"""
    investor_message: str
    selected_project: Optional[str] = None
    session_id: Optional[str] = None

class ChatRequest(BaseModel):
    """Chat request schema"""
    investor_message: str
    selected_project: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    stream: bool = False

class ChatResponse(BaseModel):
    """Chat response schema"""
    message: str
    citations: List[Citation] = []
    confidence: ConfidenceLevel = ConfidenceLevel.UNKNOWN
    project: Optional[str] = None
    requires_project_selection: bool = False
    project_options: Optional[List[ProjectInfo]] = None
    metadata: Optional[Dict[str, Any]] = None

class DocumentChunk(BaseModel):
    """Document chunk for vector storage"""
    content: str
    metadata: Dict[str, Any]
    embedding: Optional[List[float]] = None

class InvestorProfile(BaseModel):
    """Investor profile"""
    id: str
    name: str
    email: str
    tier: str = "standard"  # standard, premium, partner
    nda_signed: bool = False
    projects_access: List[str] = []
    last_active: Optional[datetime] = None

class AuditLog(BaseModel):
    """Audit log entry"""
    id: str
    user_id: str
    project: str
    question: str
    answer: str
    citations: List[Citation]
    confidence: ConfidenceLevel
    timestamp: datetime
    metadata: Dict[str, Any] = {}

