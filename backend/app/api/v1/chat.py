from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from typing import List, Optional, Dict, Any
import json
import asyncio
from datetime import datetime
import logging

from app.models.schemas import (
    ChatRequest, 
    ChatResponse, 
    ProjectCatalog,
    InvestorMessage
)
from app.services.rag_service import RAGService
from app.services.project_service import ProjectService
from app.core.dependencies import get_current_user
from app.core.security import verify_token
from app.utils.redline_enforcer import RedlineEnforcer

router = APIRouter()
logger = logging.getLogger(__name__)

# In-memory conversation store (use Redis in production)
conversation_store = {}

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """Handle chat requests with RAG"""
    try:
        # Initialize services
        rag_service = RAGService()
        project_service = ProjectService()
        
        # Get or detect project
        project = request.selected_project
        if not project:
            project = project_service.detect_project(request.investor_message)
            if not project:
                # Return project selection prompt
                catalog = project_service.get_catalog()
                return ChatResponse(
                    message="Please select a project to continue.",
                    project_options=catalog.projects,
                    requires_project_selection=True
                )
        
        # Get redlines for project
        redlines = project_service.get_redlines(project)
        
        # Retrieve relevant context
        context = await rag_service.retrieve_context(
            query=request.investor_message,
            project=project,
            investor_tier=current_user.get("tier", "standard")
        )
        
        # Generate response with redline enforcement
        response = await rag_service.generate_response(
            question=request.investor_message,
            context=context,
            project=project,
            redlines=redlines,
            investor_profile=current_user
        )
        
        # Audit log
        await log_interaction(
            user_id=current_user["id"],
            project=project,
            question=request.investor_message,
            response=response,
            context=context
        )
        
        return ChatResponse(
            message=response["answer"],
            citations=response["citations"],
            confidence=response["confidence"],
            project=project
        )
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """WebSocket endpoint for streaming chat"""
    await websocket.accept()
    
    try:
        # Authenticate via token in query params
        token = websocket.query_params.get("token")
        if not token:
            await websocket.close(code=1008)
            return
            
        user_payload = verify_token(token)
        if not user_payload:
            await websocket.close(code=1008)
            return
        
        # Convert payload to user dict format (same as get_current_user)
        user = {
            "id": user_payload.get("sub", "anonymous"),
            "email": user_payload.get("email", "anonymous@example.com"),
            "tier": user_payload.get("tier", "standard"),
            "name": user_payload.get("name", "Anonymous")
        }
        
        conversation_id = f"{user['id']}_{datetime.now().timestamp()}"
        
        while True:
            # Receive message
            data = await websocket.receive_json()
            message = InvestorMessage(**data)
            
            # Initialize services
            rag_service = RAGService()
            project_service = ProjectService()
            
            # Get or detect project
            project = message.selected_project
            logger.info(f"Received message: '{message.investor_message}', selected_project: {project}")
            
            if not project:
                # Try to detect project from message
                project = project_service.detect_project(message.investor_message)
                logger.info(f"Project detection result: {project}")
                
                if not project:
                    # Only ask for project selection if we can't detect it
                    logger.warning(f"Could not detect project from message: '{message.investor_message}'")
                    catalog = project_service.get_catalog()
                    await websocket.send_json({
                        "type": "project_selection",
                        "projects": [p.model_dump() for p in catalog.projects],
                        "message": "Which project are you interested in?"
                    })
                    continue
                else:
                    logger.info(f"Auto-detected project: {project}")
            
            # Get redlines for project
            redlines = project_service.get_redlines(project)
            
            # Send detected project if it was auto-detected
            if not message.selected_project and project:
                await websocket.send_json({
                    "type": "project_detected",
                    "project": project
                })
            
            # Stream response
            async for chunk in rag_service.stream_response(
                question=message.investor_message,
                project=project,
                investor_profile=user
            ):
                # Add project to chunk for frontend state management
                chunk_with_project = {**chunk, "project": project}
                await websocket.send_json(chunk_with_project)
                
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        await websocket.close(code=1011)

@router.get("/projects", response_model=ProjectCatalog)
async def get_projects(current_user: dict = Depends(get_current_user)):
    """Get available projects"""
    project_service = ProjectService()
    return project_service.get_catalog()

async def log_interaction(
    user_id: str,
    project: str,
    question: str,
    response: Dict[str, Any],
    context: List[Dict]
):
    """Log interaction for audit trail"""
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "user_id": user_id,
        "project": project,
        "question": question,
        "response": response,
        "context_sources": [c["metadata"]["source"] for c in context],
        "citations": response.get("citations", []),
        "confidence": response.get("confidence")
    }
    
    # In production, store in database or logging service
    logger.info(f"AUDIT: {json.dumps(log_entry)}")

