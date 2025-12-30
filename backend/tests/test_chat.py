import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.rag_service import RAGService
from app.models.schemas import ChatRequest

@pytest.mark.asyncio
async def test_rag_service_retrieval():
    """Test RAG service retrieval"""
    with patch('app.services.rag_service.VectorStore') as mock_vector_store:
        mock_store = AsyncMock()
        mock_store.search.return_value = [
            {
                "content": "Test content",
                "metadata": {"source": "test.md", "project": "buynbee"},
                "score": 0.9
            }
        ]
        mock_store.embed_text.return_value = [0.1] * 768
        mock_vector_store.return_value = mock_store
        
        rag_service = RAGService()
        context = await rag_service.retrieve_context(
            query="Test question",
            project="buynbee"
        )
        
        assert len(context) > 0
        assert context[0]["content"] == "Test content"

@pytest.mark.asyncio
async def test_redline_enforcement():
    """Test redline enforcement"""
    from app.utils.redline_enforcer import RedlineEnforcer
    
    enforcer = RedlineEnforcer()
    
    # Test with invented metric
    response = {
        "answer": "We have 1000 paying customers.",
        "details": [],
        "citations": [],
        "confidence": "verified"
    }
    
    validated = enforcer.validate(
        response=response,
        question="How many customers?",
        project="buynbee"
    )
    
    assert validated["redaction_applied"] == True
    assert "violations" in validated

def test_project_detection():
    """Test project detection from messages"""
    from app.services.project_service import ProjectService
    
    service = ProjectService()
    
    # Test explicit project mention
    project = service.detect_project("Tell me about Buynbee")
    assert project == "buynbee"
    
    # Test keyword detection
    project = service.detect_project("How does your commerce platform work?")
    assert project == "buynbee"  # Based on keyword "commerce"
    
    # Test no detection
    project = service.detect_project("Hello there")
    assert project is None

