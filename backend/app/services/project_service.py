import os
import yaml
import json
from typing import List, Dict, Any, Optional
import logging
from pathlib import Path

from app.models.schemas import ProjectCatalog, ProjectInfo
from app.core.config import settings, Environment

logger = logging.getLogger(__name__)

class ProjectService:
    """Service for managing projects and their configurations"""
    
    def __init__(self):
        # Try storage path first, fallback to structure directory
        storage_kb_path = Path(settings.LOCAL_STORAGE_PATH) / "knowledge_base"
        structure_kb_path = Path(__file__).parent.parent / "knowledge_base" / "structure"
        
        if storage_kb_path.exists() and (storage_kb_path / "projects").exists():
            self.kb_path = storage_kb_path
        elif structure_kb_path.exists() and (structure_kb_path / "projects").exists():
            self.kb_path = structure_kb_path
        else:
            # Default to structure directory if neither exists
            self.kb_path = structure_kb_path
        
        self.projects_cache = {}
        self.redlines_cache = {}
        
        # Load project catalog
        self._load_catalog()
    
    def get_catalog(self) -> ProjectCatalog:
        """Get available projects catalog"""
        return ProjectCatalog(
            projects=[
                ProjectInfo(
                    id=project_id,
                    name=self._get_project_name(project_id),
                    description=self._get_project_description(project_id),
                    status=self._get_project_status(project_id)
                )
                for project_id in self.projects_cache.keys()
            ]
        )
    
    def detect_project(self, message: str) -> Optional[str]:
        """Detect project from investor message"""
        if not message or not message.strip():
            return None
            
        message_lower = message.lower().strip()
        logger.debug(f"Detecting project from message: '{message}'")
        
        # Known project IDs - check these first (works even if cache is empty)
        # Check both exact match and substring match
        known_project_ids = ["buynbee", "mirabilary", "dutie"]
        for project_id in known_project_ids:
            project_id_lower = project_id.lower()
            # Check if project ID appears in message (as whole word or part of word)
            if project_id_lower in message_lower:
                logger.info(f"Detected project '{project_id}' from message (direct match)")
                return project_id
        
        # Check project names from cache (if available)
        project_names_map = self._get_project_names_map()
        for project_id, project_name in project_names_map.items():
            project_name_lower = project_name.lower() if project_name else ""
            if project_id.lower() in message_lower or (project_name_lower and project_name_lower in message_lower):
                logger.info(f"Detected project '{project_id}' from message (name match: {project_name})")
                return project_id
        
        # Check for project-specific keywords
        project_keywords = {
            "buynbee": ["commerce", "e-commerce", "ecommerce", "shopify", "merchant", "buy n bee", "buy-n-bee", "buybee"],
            "mirabilary": ["venture", "incubation", "founder", "startup", "accelerator"],
            "dutie": ["duty", "tax", "compliance", "regulation", "customs"]
        }
        
        for project_id, keywords in project_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                logger.info(f"Detected project '{project_id}' from message (keyword match)")
                return project_id
        
        logger.debug(f"No project detected from message: '{message}'")
        return None
    
    def get_redlines(self, project: str) -> Dict[str, Any]:
        """Get redlines for specific project"""
        cache_key = f"{project}_redlines"
        
        if cache_key in self.redlines_cache:
            return self.redlines_cache[cache_key]
        
        try:
            # Load project redlines
            project_redlines_path = self.kb_path / "projects" / project / "redlines" / "project_redlines.md"
            global_redlines_path = self.kb_path / "shared" / "policies" / "global_redlines.md"
            
            redlines = {
                "global": self._load_redlines_file(global_redlines_path),
                "project": self._load_redlines_file(project_redlines_path)
            }
            
            self.redlines_cache[cache_key] = redlines
            return redlines
            
        except Exception as e:
            logger.error(f"Error loading redlines for {project}: {str(e)}")
            return {
                "global": "No global redlines available.",
                "project": "No project redlines available."
            }
    
    def get_global_redlines(self) -> str:
        """Get global redlines"""
        global_path = self.kb_path / "shared" / "policies" / "global_redlines.md"
        return self._load_redlines_file(global_path)
    
    def get_project_structure(self, project: str) -> Dict[str, List[str]]:
        """Get document structure for a project"""
        project_path = self.kb_path / "projects" / project
        
        if not project_path.exists():
            return {}
        
        structure = {}
        for folder in ["pitch", "data-room", "tech", "legal", "faqs"]:
            folder_path = project_path / folder
            if folder_path.exists():
                structure[folder] = [
                    f.name for f in folder_path.iterdir() 
                    if f.is_file() and not f.name.startswith(".")
                ]
        
        return structure
    
    def _load_catalog(self):
        """Load project catalog from knowledge base"""
        projects_path = self.kb_path / "projects"
        
        if not projects_path.exists():
            # In development, create directory structure if it doesn't exist
            if settings.ENVIRONMENT == Environment.DEVELOPMENT:
                projects_path.mkdir(parents=True, exist_ok=True)
                logger.info(f"Created knowledge base directory: {projects_path}")
            else:
                logger.warning(f"Knowledge base path not found: {projects_path}")
            return
        
        for project_dir in projects_path.iterdir():
            if project_dir.is_dir():
                project_id = project_dir.name
                self.projects_cache[project_id] = {
                    "path": project_dir,
                    "config": self._load_project_config(project_dir)
                }
    
    def _load_project_config(self, project_path: Path) -> Dict[str, Any]:
        """Load project configuration"""
        config_path = project_path / "project_config.yaml"
        
        if config_path.exists():
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        
        # Default configuration
        return {
            "name": project_path.name.title(),
            "description": f"{project_path.name.title()} project",
            "status": "active",
            "access_level": "standard"
        }
    
    def _load_redlines_file(self, path: Path) -> str:
        """Load redlines from file"""
        if path.exists():
            with open(path, 'r') as f:
                return f.read()
        return "No redlines defined."
    
    def _get_project_name(self, project_id: str) -> str:
        """Get project display name"""
        if project_id in self.projects_cache:
            return self.projects_cache[project_id]["config"].get("name", project_id.title())
        return project_id.title()
    
    def _get_project_description(self, project_id: str) -> str:
        """Get project description"""
        if project_id in self.projects_cache:
            return self.projects_cache[project_id]["config"].get("description", "")
        return ""
    
    def _get_project_status(self, project_id: str) -> str:
        """Get project status"""
        if project_id in self.projects_cache:
            return self.projects_cache[project_id]["config"].get("status", "unknown")
        return "unknown"
    
    def _get_project_names_map(self) -> Dict[str, str]:
        """Get mapping of project IDs to names"""
        return {
            project_id: self._get_project_name(project_id)
            for project_id in self.projects_cache.keys()
        }

