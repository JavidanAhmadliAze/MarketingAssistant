from fastapi import APIRouter, Depends, HTTPException
from backend.db import get_async_session
from backend.schemas.schemas import MetricsResponse, QuantitativeMetricsResponse
from backend.repositories.dashboard_repository import DashboardRepository
from sqlalchemy.ext.asyncio import AsyncSession


router = APIRouter(prefix="/videos", tags=["videos"])

@router.get("/{video_id}/details", response_model=MetricsResponse)
async def get_details(video_id: int,
                      db: AsyncSession = Depends(get_async_session)):

    repo = DashboardRepository(db)
    details = await repo.get_details(video_id)

    if not details:
        raise HTTPException(
            status_code=404,
            detail=f"Details for video {video_id} not found"
        )
    ai_results, metrics= details

    return MetricsResponse(
        reach=metrics.reach,
        impressions=metrics.impressions,
        likes=metrics.likes,
        comments_count=metrics.comments_count,
        shares=metrics.shares,
        video_views=metrics.video_views,
        insights=ai_results,
        # for calculation on fly
        campaign_spend=metrics.campaign_spend,
        unit_price=metrics.unit_price,
        conversions=metrics.conversions,
        clicks=metrics.clicks,
    )

@router.get("/metrics/all", response_model=list[QuantitativeMetricsResponse])
async def get_all_metrics(db: AsyncSession = Depends(get_async_session)):
    repo = DashboardRepository(db)
    rows = await repo.get_all_metrics()

    return [
        QuantitativeMetricsResponse(
            id=metrics.id,
            video_id=metrics.video_id,
            username=username,
            reach=metrics.reach,
            impressions=metrics.impressions,
            likes=metrics.likes,
            comments_count=metrics.comments_count,
            shares=metrics.shares,
            video_views=metrics.video_views,
            conversions=metrics.conversions,
            unit_price=float(metrics.unit_price),
            campaign_spend=float(metrics.campaign_spend),
            clicks=metrics.clicks,
        )
        for metrics, username in rows
    ]