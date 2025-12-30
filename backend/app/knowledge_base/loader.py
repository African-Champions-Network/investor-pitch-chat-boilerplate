import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Optional

from app.utils.document_parser import DocumentParser
from app.utils.chunking import InvestorDocumentChunker
from app.services.vector_store import VectorStore
from app.core.config import settings

logger = logging.getLogger(__name__)

class KnowledgeBaseLoader:
    """Load and index knowledge base documents"""
    
    def __init__(self):
        self.parser = DocumentParser()
        self.chunker = InvestorDocumentChunker()
        self.vector_store = VectorStore()
        # Try storage path first, fallback to structure directory
        storage_kb_path = Path(settings.LOCAL_STORAGE_PATH) / "knowledge_base"
        structure_kb_path = Path(__file__).parent / "structure"
        
        # Check if storage has projects (and they're not empty)
        storage_has_projects = False
        if storage_kb_path.exists() and (storage_kb_path / "projects").exists():
            # Check if there are actual project directories (not just an empty projects folder)
            projects_path = storage_kb_path / "projects"
            project_dirs = [d for d in projects_path.iterdir() if d.is_dir() and not d.name.startswith('.')]
            if project_dirs:
                storage_has_projects = True
        
        if storage_has_projects:
            self.kb_path = storage_kb_path
            logger.info(f"Using knowledge base from storage: {self.kb_path}")
        elif structure_kb_path.exists() and (structure_kb_path / "projects").exists():
            self.kb_path = structure_kb_path
            logger.info(f"Using knowledge base from structure directory: {self.kb_path}")
        else:
            # Default to structure directory if neither exists (will create on first use)
            self.kb_path = structure_kb_path
            logger.warning(f"Neither storage nor structure knowledge base found, defaulting to: {self.kb_path}")
    
    async def load_all(self):
        """Load all projects into vector store"""
        logger.info("Starting knowledge base load...")
        
        projects_path = self.kb_path / "projects"
        if not projects_path.exists():
            logger.error(f"Projects directory not found: {projects_path}")
            return
        
        project_count = 0
        for project_dir in projects_path.iterdir():
            if project_dir.is_dir() and not project_dir.name.startswith('.'):
                await self.load_project(project_dir.name)
                project_count += 1
        
        logger.info(f"Knowledge base load complete! Loaded {project_count} project(s)")
    
    async def load_project(self, project_id: str):
        """Load a single project"""
        logger.info(f"Loading project: {project_id}")
        
        project_path = self.kb_path / "projects" / project_id
        
        # Define folder types and their document types
        folder_types = {
            "pitch": "pitch",
            "data-room": "data_room",
            "legal": "legal",
            "tech": "tech",
            "faqs": "pitch"
        }
        
        all_documents = []
        
        for folder, doc_type in folder_types.items():
            folder_path = project_path / folder
            if folder_path.exists():
                documents = await self._load_folder(
                    folder_path, project_id, doc_type
                )
                all_documents.extend(documents)
        
        # Add to vector store
        if all_documents:
            await self.vector_store.add_documents(all_documents, project_id)
            logger.info(f"Added {len(all_documents)} chunks for {project_id}")
    
    async def _load_folder(
        self,
        folder_path: Path,
        project: str,
        doc_type: str
    ) -> List[Dict]:
        """Load all documents in a folder"""
        documents = []
        
        for file_path in folder_path.iterdir():
            if file_path.is_file() and not file_path.name.startswith('.'):
                try:
                    # Parse file
                    parsed = self.parser.parse_file(
                        str(file_path), project, doc_type
                    )
                    
                    # Chunk based on document type
                    chunks = self.chunker.chunk_document(parsed, doc_type)
                    
                    # Add file metadata
                    # Calculate relative path - try relative to kb_path, fallback to filename
                    try:
                        source_path = str(file_path.relative_to(self.kb_path))
                    except ValueError:
                        # If file_path is not relative to kb_path, use relative to projects
                        try:
                            source_path = str(file_path.relative_to(self.kb_path / "projects" / project))
                        except ValueError:
                            source_path = file_path.name
                    
                    for chunk in chunks:
                        chunk["metadata"].update({
                            "source": source_path,
                            "document_type": doc_type,
                            "access_level": self._get_access_level(doc_type),
                            "status": "approved"
                        })
                    
                    documents.extend(chunks)
                    
                    logger.debug(f"Loaded {file_path.name}: {len(chunks)} chunks")
                    
                except Exception as e:
                    logger.error(f"Error loading {file_path}: {str(e)}")
        
        return documents
    
    def _get_access_level(self, doc_type: str) -> str:
        """Determine access level based on document type"""
        if doc_type == "data_room":
            return "nda_required"
        elif doc_type == "legal":
            return "premium"
        else:
            return "public"

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    loader = KnowledgeBaseLoader()
    asyncio.run(loader.load_all())

