from fastapi import APIRouter, Depends
from app.models.schemas import ProjectCatalog
from app.services.project_service import ProjectService
from app.core.dependencies import get_current_user

router = APIRouter()

@router.get("/projects", response_model=ProjectCatalog)
async def get_projects(current_user: dict = Depends(get_current_user)):
    """Get available projects"""
    project_service = ProjectService()
    return project_service.get_catalog()

