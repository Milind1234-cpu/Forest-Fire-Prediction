"""Forecasting route — GET /api/forecast."""

import logging
from datetime import datetime

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from services.forecasting_service import forecast

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["forecasting"])


@router.get("/forecast")
async def forecast_fire_risk(days: int = Query(default=7, ge=1, le=30)):
    try:
        result = forecast(days)
        return result
    except Exception as exc:
        logger.error("Forecasting endpoint error: %s", exc, exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "error": True,
                "message": str(exc),
                "timestamp": datetime.utcnow().isoformat() + "Z",
            },
        )
