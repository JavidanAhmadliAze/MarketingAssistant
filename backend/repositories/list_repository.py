from sqlalchemy import select
from backend.models.db_model import Influencer, Video
from backend.schemas.schemas import InfluencerList


class ListRepository:
    def __init__(self, session):
        self.session = session

    async def get_influencers(self, limit, offset):

        query = select(Influencer).order_by(Influencer.username.asc()).offset(offset).limit(limit)

        result = await self.session.execute(query)
        influencers = result.scalars().all()

        return influencers

    async def get_videos(self, influencer_id):

        query = select(Video).where(Video.influencer_id == influencer_id).order_by(Video.video_name)
        result = await self.session.execute(query)
        videos = result.scalars().all()
        return videos



