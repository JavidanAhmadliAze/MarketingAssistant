from pydantic import BaseModel, Field, computed_field, ConfigDict
from typing_extensions import Optional, List, Any, Dict
import uuid

class UrlRequest(BaseModel):

    url : str = Field(description="URL for analyzing exact video")

class UrlResponse(BaseModel):

    video_url : str = Field(description="URL of the existing video")
    video_id : int = Field(description="Corresponding ID to the url")
    status : str = Field(description="Status of delivering data")


class VideoReport(BaseModel):

    video_id : int
    video_name: str
    video_link: str

class MetricsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    # Raw Data (What happened)
    conversions: int = Field(exclude=True)
    unit_price: float = Field(exclude=True)
    campaign_spend: float = Field(exclude=True)
    clicks: int = Field(exclude=True)

    reach: int
    impressions: int
    likes: int
    comments_count: int
    shares: int
    video_views: int


    @computed_field
    @property
    def engagement_rate(self)->float:
        if self.video_views==0:
            return 0.0
        return round(((self.shares + self.comments_count + self.likes)/self.video_views) * 100,2)

    @computed_field
    @property
    def ctr(self)->float:
        if self.impressions == 0:
            return 0.0
        return round((self.clicks / self.impressions) * 100, 2)

    @computed_field
    @property
    def conversion_rate(self)->float:
        if self.reach == 0:
            return 0.0
        return round((self.conversions / self.reach) * 100, 2)


    @computed_field
    @property
    def sales_revenue(self)->float:
        return self.unit_price * self.conversions

    @computed_field
    @property
    def roi(self)->float:
        if self.campaign_spend <= 0:
            return 0.0

        return round(((self.sales_revenue-self.campaign_spend )/ self.campaign_spend) * 100, 2)

    @computed_field
    @property
    def cpa(self)->float:
        if self.campaign_spend <= 0:
            return 0.0
        return round((self.campaign_spend / self.conversions) , 2)

    # Qualitative Data
    insights: Dict[str, Any] = Field(
        default=None,
        description="The raw AI-generated audit results and unstructured data"
    )

class InfluencerList(BaseModel):
    id : uuid.UUID
    influencer_name : Optional[str] = Field(description="List of Influencers to see every contributor")
    platform : Optional[str] = Field(description="The platform of the influencer")

class QuantitativeMetricsResponse(BaseModel):
    id: int
    video_id: int
    username: str | None
    reach: int
    impressions: int
    likes: int
    comments_count: int
    shares: int
    video_views: int
    conversions: int
    unit_price: float
    campaign_spend: float
    clicks: int

    model_config = ConfigDict(from_attributes=True)

class VideoList(BaseModel):
    id : int
    video_name : str

class SyntheticData(BaseModel):
    reach: int
    impressions: int
    shares: int
    conversions: int
    unit_price: float
    campaign_spend: float
    clicks : int

class ABSAItem(BaseModel):

    aspect: str= Field(description="The aspect of the comment")
    score: float = Field(description="The score of the aspect")
    snippet: str= Field(description="The snippet of the aspect")
    sentiment: str = Field(description="The sentiment of the aspect")

class AIResponse(BaseModel):
    ai_result : List[ABSAItem]



