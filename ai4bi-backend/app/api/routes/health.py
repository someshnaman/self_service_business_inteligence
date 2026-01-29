from fastapi import APIRouter
from datetime import datetime

from app.config import get_settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    settings = get_settings()
    
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "timestamp": datetime.utcnow().isoformat(),
        "components": {
            "api": "healthy"
            # Add more component checks later
        }
    }
