import uuid
import logging
from typing import Dict, Any
from sqlalchemy import select
from backend.models.db_model import Influencer, Video, QuantitativeMetrics, Status, Platforms
from backend.schemas.schemas import SyntheticData

logger = logging.getLogger(__name__)


# ── Async Repository — FastAPI ─────────────────────
class AuditRepository:
    def __init__(self, session):
        self.session = session

    async def get_video(self, url):
        query = select(Video).where(Video.video_link == url)
        result = await self.session.execute(query)
        video = result.scalar_one_or_none()
        return video if video else None

    async def initialize_new_video(self, url):
        new_influencer = Influencer(id=uuid.uuid4())
        self.session.add(new_influencer)

        new_video = Video(influencer_id=new_influencer.id,
                          video_link=url)
        self.session.add(new_video)

        await self.session.commit()
        await self.session.refresh(new_video)

        return new_influencer, new_video


# ── Sync Repository — Celery ───────────────────────
class AuditRepositorySync:
    def __init__(self, session):
        self.session = session

    def finalize_video_audit(self, video_id: int, scraped_data: dict, synthetic_data: SyntheticData, ai_data: Dict[str, Any]):
        # 1. Fetch Video with Joined Influencer to avoid extra queries
        video = self.session.query(Video).filter(Video.id == video_id).first()

        if not video:
            logger.error(f"Video {video_id} not found. Silent exit prevented.")
            return

        # 2. Basic Metadata Update
        video.video_link = scraped_data["video_link"]
        video.video_name = scraped_data["video_name"]
        video.ai_audit_results = ai_data
        video.raw_comments_data = scraped_data["comments"]
        video.status = Status.COMPLETED

        # 3. SAFE INFLUENCER LINKING
        inf = self.session.query(Influencer).filter(
            Influencer.username == scraped_data["influencer"]
        ).first()

        if inf:
            video.influencer_id = inf.id
        else:
            if video.influencer:
                video.influencer.username = scraped_data["influencer"]
                video.influencer.subscriber_count = scraped_data["subscriber_count"]

                link = scraped_data["video_link"].lower()
                if any(x in link for x in ["youtube.com", "youtu.be"]):
                    video.influencer.platform = Platforms.YOUTUBE
                elif "tiktok.com" in link:
                    video.influencer.platform = Platforms.TIKTOK
                elif "instagram.com" in link:
                    video.influencer.platform = Platforms.INSTAGRAM

        # 4. Metrics Creation
        metrics = QuantitativeMetrics(
            video_id=video.id,
            video_views=scraped_data["views"],
            likes=scraped_data["likes"],
            comments_count=scraped_data["total_comment_count"],
            reach=synthetic_data.reach,
            impressions=synthetic_data.impressions,
            shares=synthetic_data.shares,
            conversions=synthetic_data.conversions,
            campaign_spend=synthetic_data.campaign_spend,
            unit_price=synthetic_data.unit_price,
            clicks=synthetic_data.clicks,
        )

        self.session.add(metrics)

        try:
            self.session.commit()
        except Exception as e:
            self.session.rollback()
            logger.error(f"Finalize Audit Failed for {video_id}: {e}")
            raise

    def clean_up_failed_audit(self, influencer_id: uuid.UUID, video_id: int):
        video = self.session.query(Video).filter(Video.id == video_id).first()

        if not video:
            logger.warning(f"Cleanup: Video {video_id} not found.")
            return

        total_videos = self.session.query(Video).filter(Video.influencer_id == influencer_id).count()

        influencer = video.influencer

        self.session.delete(video)

        if influencer and total_videos <= 1:
            self.session.delete(influencer)
            logger.info(f"Deleted orphan influencer: {influencer_id}")

        self.session.commit()