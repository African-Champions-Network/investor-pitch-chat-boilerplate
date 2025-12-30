from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
import logging
from typing import AsyncGenerator
import asyncio

from app.api.v1 import chat, documents, projects
from app.core.config import settings
from app.core.dependencies import get_current_user
from app.services.vector_store import VectorStore
from app.services.deepseek_service import DeepSeekService
from app.knowledge_base.loader import KnowledgeBaseLoader

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Lifespan context manager for startup/shutdown events"""
    # Startup
    logger.info("Starting Investor Pitch Chat API")
    
    # Initialize services
    VectorStore.initialize()
    DeepSeekService.initialize()
    
    # Load knowledge base if empty
    try:
        vector_store = VectorStore()
        health = await vector_store.health_check()
        
        # Check if vector store is empty or collection doesn't exist
        document_count = health.get("document_count", 0)
        if document_count == 0:
            logger.info("Vector store is empty, loading knowledge base...")
            loader = KnowledgeBaseLoader()
            await loader.load_all()
        else:
            logger.info(f"Vector store already has {document_count} documents, skipping knowledge base load")
    except Exception as e:
        logger.warning(f"Could not check/load knowledge base: {str(e)}")
        logger.warning("Application will continue, but knowledge base may not be loaded")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Investor Pitch Chat API")
    await VectorStore.close()
    await DeepSeekService.close()

# Create FastAPI app
app = FastAPI(
    title="Investor Pitch Assistant API",
    description="Secure, evidence-based investor Q&A system",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
app.include_router(documents.router, prefix="/api/v1", tags=["documents"])
app.include_router(projects.router, prefix="/api/v1", tags=["projects"])

@app.get("/")
async def root():
    return {"message": "Investor Pitch Chat API", "status": "operational"}

@app.get("/health")
async def health_check():
    vector_store = VectorStore()
    deepseek = DeepSeekService()
    return {
        "status": "healthy",
        "services": {
            "vector_store": await vector_store.health_check(),
            "deepseek": await deepseek.health_check()
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )

