from fastapi import APIRouter, Depends
from backend.db import get_async_session
from backend.schemas.schemas import UrlResponse, UrlRequest
from sqlalchemy.ext.asyncio import AsyncSession
from backend.celery_app import celery_app
from backend.repositories.audit_repository import AuditRepository

router = APIRouter(prefix='/audit', tags=["audit","stream"])

@router.post("/",response_model=UrlResponse)
async def url_handler(url : UrlRequest,
                      db : AsyncSession = Depends(get_async_session)):


    repo = AuditRepository(db)

    video = await repo.get_video(url.url)

    if video:
        return UrlResponse(
            video_url=url.url,
            video_id=video.id,
            status=video.status.value,
        )

    new_influencer, new_video = await repo.initialize_new_video(url.url)

    celery_app.send_task("run_full_video_audit", args=[new_influencer.id,new_video.id, url.url])

    return UrlResponse(
        video_id=new_video.id,
        video_url=url.url,
        status=new_video.status.value,
    )
