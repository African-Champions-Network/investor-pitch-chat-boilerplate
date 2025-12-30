from qdrant_client import QdrantClient, models
from qdrant_client.http import models as qmodels
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict, Any, Optional
import logging
import asyncio
from functools import lru_cache

from app.core.config import settings

logger = logging.getLogger(__name__)

class VectorStore:
    """Vector database service using Qdrant"""
    
    _instance = None
    _client = None
    _embedding_model = None
    
    @classmethod
    def initialize(cls):
        """Initialize singleton instance"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    @classmethod
    async def close(cls):
        """Close connections"""
        if cls._instance and cls._instance._client:
            cls._instance._client.close()
            cls._instance._client = None
            cls._instance = None
    
    def __init__(self):
        if VectorStore._instance is None:
            VectorStore._instance = self
            # Initialize Qdrant client
            VectorStore._client = QdrantClient(
                url=settings.VECTOR_DB_URL,
                api_key=settings.VECTOR_DB_API_KEY,
                timeout=30.0
            )
            self._client = VectorStore._client
            
            # Initialize embedding model
            VectorStore._embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            self._embedding_model = VectorStore._embedding_model
            
            # Ensure collections exist
            self._ensure_collections()
        else:
            self._client = VectorStore._client
            self._embedding_model = VectorStore._embedding_model
    
    async def embed_text(self, text: str) -> List[float]:
        """Generate embedding for text"""
        try:
            # Use sync in async context (CPU-bound)
            loop = asyncio.get_event_loop()
            embedding = await loop.run_in_executor(
                None,
                self._embedding_model.encode,
                text
            )
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Embedding error: {str(e)}")
            raise
    
    async def search(
        self,
        embedding: List[float],
        filters: Optional[Dict[str, Any]] = None,
        limit: int = 10,
        score_threshold: float = 0.5
    ) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        try:
            search_result = self._client.search(
                collection_name="investor_documents",
                query_vector=embedding,
                query_filter=self._build_qdrant_filter(filters),
                limit=limit,
                score_threshold=score_threshold
            )
            
            results = []
            for hit in search_result:
                results.append({
                    "content": hit.payload.get("content", ""),
                    "metadata": hit.payload.get("metadata", {}),
                    "score": hit.score
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Search error: {str(e)}")
            return []
    
    async def add_documents(
        self,
        documents: List[Dict[str, Any]],
        project: str,
        collection_name: str = "investor_documents"
    ):
        """Add documents to vector store"""
        try:
            points = []
            
            for doc in documents:
                # Generate embedding
                embedding = await self.embed_text(doc["content"])
                
                # Create point
                point = models.PointStruct(
                    id=doc["metadata"]["chunk_id"],
                    vector=embedding,
                    payload={
                        "content": doc["content"],
                        "metadata": doc["metadata"],
                        "project": project,
                        "type": doc["metadata"].get("type", "document"),
                        "access_level": doc["metadata"].get("access_level", "public"),
                        "status": doc["metadata"].get("status", "approved")
                    }
                )
                points.append(point)
            
            # Upsert to Qdrant
            self._client.upsert(
                collection_name=collection_name,
                points=points
            )
            
            logger.info(f"Added {len(points)} documents for project {project}")
            
        except Exception as e:
            logger.error(f"Add documents error: {str(e)}")
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Check vector store health"""
        try:
            if not self._client:
                return {"status": "unhealthy", "error": "Client not initialized"}
            
            # Check connection
            collections = self._client.get_collections()
            
            # Check investor_documents collection
            try:
                collection_info = self._client.get_collection("investor_documents")
                return {
                    "status": "healthy",
                    "collections": len(collections.collections),
                    "document_count": collection_info.points_count,
                    "vector_size": collection_info.config.params.vectors.size
                }
            except Exception:
                return {
                    "status": "degraded",
                    "collections": len(collections.collections),
                    "error": "investor_documents collection not found"
                }
            
        except Exception as e:
            logger.error(f"Vector store health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "error": str(e)
            }
    
    def _ensure_collections(self):
        """Ensure required collections exist"""
        try:
            collections = self._client.get_collections()
            collection_names = [c.name for c in collections.collections]
            
            if "investor_documents" not in collection_names:
                # Create collection with proper configuration
                self._client.create_collection(
                    collection_name="investor_documents",
                    vectors_config=models.VectorParams(
                        size=settings.EMBEDDING_DIMENSION,
                        distance=models.Distance.COSINE
                    )
                )
                
                # Create payload index for filtering
                self._client.create_payload_index(
                    collection_name="investor_documents",
                    field_name="project",
                    field_schema=models.PayloadSchemaType.KEYWORD
                )
                
                self._client.create_payload_index(
                    collection_name="investor_documents",
                    field_name="access_level",
                    field_schema=models.PayloadSchemaType.KEYWORD
                )
                
                self._client.create_payload_index(
                    collection_name="investor_documents",
                    field_name="status",
                    field_schema=models.PayloadSchemaType.KEYWORD
                )
                
                logger.info("Created investor_documents collection")
                
        except Exception as e:
            logger.error(f"Collection creation error: {str(e)}")
            raise
    
    def _build_qdrant_filter(self, filters: Optional[Dict[str, Any]]) -> Optional[models.Filter]:
        """Convert generic filters to Qdrant filter"""
        if not filters:
            return None
        
        qdrant_filters = []
        
        # Fields stored at top level of payload (not in metadata)
        top_level_fields = {"project", "status", "access_level", "type"}
        
        if "must" in filters:
            for condition in filters["must"]:
                if "match" in condition:
                    key = condition["key"]
                    value = condition["match"]["value"]
                    
                    # Use top-level field path for fields stored directly in payload
                    # Otherwise, use metadata path
                    if key in top_level_fields:
                        field_path = key
                    else:
                        field_path = f"metadata.{key}"
                    
                    if isinstance(value, dict) and "in" in value:
                        # Handle "in" condition
                        qdrant_filters.append(
                            models.FieldCondition(
                                key=field_path,
                                match=models.MatchAny(any=value["in"])
                            )
                        )
                    else:
                        # Handle exact match
                        qdrant_filters.append(
                            models.FieldCondition(
                                key=field_path,
                                match=models.MatchValue(value=value)
                            )
                        )
        
        if qdrant_filters:
            return models.Filter(must=qdrant_filters)
        
        return None

