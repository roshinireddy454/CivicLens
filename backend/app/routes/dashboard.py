from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.schemas.dashboard import DashboardStatistics, MapResponse
from app.services.dashboard_service import get_dashboard_statistics, get_map_issues

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/statistics", response_model=DashboardStatistics)
def dashboard_statistics(db: Session = Depends(get_db)) -> DashboardStatistics:
    """Public, anonymized civic-issue statistics. No authentication required."""
    return DashboardStatistics(**get_dashboard_statistics(db))


@router.get("/map", response_model=MapResponse)
def dashboard_map(db: Session = Depends(get_db)) -> MapResponse:
    """Public map data. Coordinates are rounded to ~110m precision for anonymity."""
    return MapResponse(items=get_map_issues(db))
