from typing import List, Dict
import logging
from app.knowledge_base.loader import KnowledgeBaseLoader

logger = logging.getLogger(__name__)

class KnowledgeBaseIndexer:
    """Index knowledge base for search"""
    
    def __init__(self):
        self.loader = KnowledgeBaseLoader()
    
    async def reindex_all(self):
        """Reindex entire knowledge base"""
        await self.loader.load_all()
    
    async def index_project(self, project_id: str):
        """Index a single project"""
        await self.loader.load_project(project_id)

