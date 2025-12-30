from sentence_transformers import SentenceTransformer
from typing import List
import asyncio
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    """Service for generating embeddings"""
    
    _model = None
    
    @classmethod
    def get_model(cls):
        """Get or initialize embedding model"""
        if cls._model is None:
            cls._model = SentenceTransformer(settings.EMBEDDING_MODEL)
        return cls._model
    
    @classmethod
    async def embed_text(cls, text: str) -> List[float]:
        """Generate embedding for text"""
        model = cls.get_model()
        loop = asyncio.get_event_loop()
        embedding = await loop.run_in_executor(
            None,
            model.encode,
            text
        )
        return embedding.tolist()
    
    @classmethod
    async def embed_batch(cls, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        model = cls.get_model()
        loop = asyncio.get_event_loop()
        embeddings = await loop.run_in_executor(
            None,
            model.encode,
            texts
        )
        return [emb.tolist() for emb in embeddings]

