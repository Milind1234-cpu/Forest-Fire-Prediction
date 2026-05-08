"""Generation route — POST /api/generate-scenario."""

import logging
from datetime import datetime

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from services.generation_service import generate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["generation"])


@router.post("/generate-scenario")
async def generate_extreme_scenario():
    try:
        result = generate()
        return result
    except Exception as exc:
        logger.error("Generation endpoint error: %s", exc, exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "error": True,
                "message": str(exc),
                "timestamp": datetime.utcnow().isoformat() + "Z",
            },
        )
