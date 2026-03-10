from fastapi import APIRouter, Depends
from backend.schemas.schemas import VideoList, InfluencerList
from backend.db import get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from typing_extensions import List
from backend.repositories.list_repository import ListRepository

router = APIRouter(prefix="/influencers",tags=["influencers"])

@router.get("/",response_model=List[InfluencerList])
async def get_list_of_influencers(
                    db : AsyncSession  = Depends(get_async_session),
                    limit : int = 50,
                    offset : int =0 ):


    repo = ListRepository(db)
    influencers = await repo.get_influencers(limit, offset)

    return [InfluencerList(
        id = influencer.id,
        influencer_name = influencer.username,
        platform=influencer.platform,
    ) for influencer in influencers]

@router.get("/{influencer_id}/videos", response_model=List[VideoList])
async def get_videos(influencer_id: str,
                     db: AsyncSession = Depends(get_async_session)):

    repo = ListRepository(db)
    videos = await repo.get_videos(influencer_id)

    return [VideoList(
        id=v.id,
        video_name=v.video_name or "Untitled Video",
    ) for v in videos]


