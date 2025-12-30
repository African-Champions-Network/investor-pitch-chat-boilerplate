from typing import List, Dict, Any
import re
import uuid
from langchain.text_splitter import RecursiveCharacterTextSplitter
import logging

logger = logging.getLogger(__name__)

class InvestorDocumentChunker:
    """Specialized chunking for investor documents"""
    
    def __init__(self):
        # Different chunking strategies for different document types
        self.strategies = {
            "pitch": {
                "chunk_size": 1500,
                "chunk_overlap": 300,
                "separators": ["\n\n", "\n", ". ", "! ", "? "]
            },
            "data_room": {
                "chunk_size": 800,
                "chunk_overlap": 150,
                "separators": ["\n\n", "\n", ". ", "; ", ": "]
            },
            "legal": {
                "chunk_size": 1000,
                "chunk_overlap": 200,
                "separators": ["\n\n", "\n", ". ", "Section ", "Article "]
            },
            "tech": {
                "chunk_size": 1200,
                "chunk_overlap": 200,
                "separators": ["\n\n", "\n", ". ", "; ", "```"]
            }
        }
    
    def chunk_document(
        self,
        content: List[Dict[str, Any]],
        document_type: str = "pitch"
    ) -> List[Dict[str, Any]]:
        """Chunk document based on type"""
        strategy = self.strategies.get(document_type, self.strategies["pitch"])
        
        # Combine all text
        full_text = "\n\n".join([chunk["text"] for chunk in content])
        
        # Create text splitter
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=strategy["chunk_size"],
            chunk_overlap=strategy["chunk_overlap"],
            separators=strategy["separators"],
            length_function=len,
            keep_separator=True
        )
        
        # Split text
        chunks = splitter.split_text(full_text)
        
        # Add metadata to chunks
        chunked_documents = []
        for i, chunk_text in enumerate(chunks):
            # Extract heading if present
            heading = self._extract_heading(chunk_text)
            
            chunked_documents.append({
                "content": chunk_text,
                "metadata": {
                    "chunk_id": str(uuid.uuid4()),
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "document_type": document_type,
                    "heading": heading,
                    "anchor": heading.replace(" ", "_").lower() if heading else f"chunk_{i}"
                }
            })
        
        return chunked_documents
    
    def _extract_heading(self, text: str) -> str:
        """Extract heading from chunk"""
        # Look for markdown headings
        heading_match = re.search(r'^(#{1,6})\s+(.+)$', text, re.MULTILINE)
        if heading_match:
            return heading_match.group(2).strip()
        
        # Look for all caps lines (common in documents)
        lines = text.split('\n')
        for line in lines[:3]:  # Check first few lines
            if len(line) < 100 and line.isupper() and len(line.split()) > 1:
                return line
        
        return ""

