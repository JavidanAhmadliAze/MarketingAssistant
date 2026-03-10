from sqlalchemy import select
from backend.models.db_model import Video, QuantitativeMetrics, Influencer


class DashboardRepository:
    def __init__(self, session):
        self.session = session

    async def get_details(self, video_id):

        query = (select(Video.ai_audit_results,QuantitativeMetrics).
                 join(QuantitativeMetrics, Video.id == QuantitativeMetrics.video_id).
                 where(QuantitativeMetrics.video_id == video_id))

        result = await self.session.execute(query)

        details = result.first()

        if not details:
            return None


        return details

    async def get_all_metrics(self):
        result = await self.session.execute(
            select(QuantitativeMetrics, Influencer.username)
            .join(Video, QuantitativeMetrics.video_id == Video.id)
            .join(Influencer, Video.influencer_id == Influencer.id)
        )
        return result.all()