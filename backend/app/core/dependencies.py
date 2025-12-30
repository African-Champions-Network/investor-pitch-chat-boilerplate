from fastapi import Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Optional
from app.core.security import verify_token
from app.core.config import settings, Environment

# Make HTTPBearer optional in development mode
security = HTTPBearer(auto_error=settings.ENVIRONMENT != Environment.DEVELOPMENT)

async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security)
) -> Dict:
    """Get current authenticated user"""
    # In development mode, allow demo token or missing credentials
    if settings.ENVIRONMENT == Environment.DEVELOPMENT:
        if not credentials:
            # Return demo user if no credentials provided
            return {
                "id": "demo-investor-1",
                "email": "demo@example.com",
                "tier": "premium",
                "name": "Demo Investor"
            }
        token = credentials.credentials
    else:
        # In production, credentials are required (enforced by HTTPBearer)
        if not credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required",
                headers={"WWW-Authenticate": "Bearer"},
            )
        token = credentials.credentials
    
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # In production, fetch user from database
    # For now, return payload
    return {
        "id": payload.get("sub", "anonymous"),
        "email": payload.get("email", "anonymous@example.com"),
        "tier": payload.get("tier", "standard"),
        "name": payload.get("name", "Anonymous")
    }

