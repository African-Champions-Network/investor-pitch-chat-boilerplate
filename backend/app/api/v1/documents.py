from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from typing import List
import logging

from app.core.dependencies import get_current_user
from app.utils.document_parser import DocumentParser
from app.utils.chunking import InvestorDocumentChunker
from app.services.vector_store import VectorStore

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/documents/upload")
async def upload_document(
    project: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Upload and index a document"""
    try:
        # Save file temporarily
        import tempfile
        import os
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            # Parse document
            parser = DocumentParser()
            parsed = parser.parse_file(tmp_path, project, "pitch")
            
            # Chunk document
            chunker = InvestorDocumentChunker()
            chunks = chunker.chunk_document(parsed, "pitch")
            
            # Add to vector store
            vector_store = VectorStore()
            await vector_store.add_documents(chunks, project)
            
            return {
                "status": "success",
                "chunks_added": len(chunks),
                "project": project
            }
        finally:
            # Clean up temp file
            os.unlink(tmp_path)
            
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents/{project}")
async def get_documents(
    project: str,
    current_user: dict = Depends(get_current_user)
):
    """Get documents for a project"""
    from app.services.project_service import ProjectService
    
    project_service = ProjectService()
    structure = project_service.get_project_structure(project)
    
    return {
        "project": project,
        "structure": structure
    }

