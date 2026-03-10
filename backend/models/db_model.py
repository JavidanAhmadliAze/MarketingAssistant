import uuid
from typing_extensions import List
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey, Enum, Numeric, Uuid, BigInteger
import enum

class Base(DeclarativeBase):
    pass

class Platforms(enum.Enum):
    YOUTUBE = "youtube"
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"

class Status(enum.Enum):

    PENDING = "Pending..."
    PROCESSING = "Processing..."
    ANALYZING = "Analyzing..."
    COMPLETED = "Completed"
    FAILED = "Failed"
    RETRIED = "Retried"


class Influencer(Base):
    __tablename__ = "influencers"

    id : Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=True)
    platform: Mapped[Platforms] = mapped_column(Enum(Platforms, name="platform_name"), default=Platforms.YOUTUBE)
    subscriber_count: Mapped[int] = mapped_column(BigInteger, default=0)

    video : Mapped[List["Video"]] = relationship(back_populates="influencer",
                                                 cascade="all, delete-orphan")

class Video(Base):
    __tablename__ = "videos"

    id : Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    influencer_id : Mapped[uuid.UUID] = mapped_column(ForeignKey("influencers.id",ondelete="CASCADE"))
    video_name: Mapped[str] = mapped_column(String, nullable=True)
    video_link : Mapped[str] = mapped_column(String, nullable=True)
    ai_audit_results: Mapped[JSONB] = mapped_column(JSONB,nullable=True)                      #  QUALITATIVE DATA
    raw_comments_data: Mapped[dict] = mapped_column(JSONB, default=[])
    status: Mapped[Status] = mapped_column(Enum(Status), default=Status.PENDING)

    influencer: Mapped["Influencer"] = relationship(back_populates="video")
    metric : Mapped["QuantitativeMetrics"] = relationship(back_populates="video", uselist=False, cascade="all, delete-orphan")

class QuantitativeMetrics(Base):
    __tablename__ = "quantitative_metrics"

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id", ondelete="CASCADE"))

    # raw data
    reach : Mapped[int] = mapped_column(BigInteger)
    impressions : Mapped[int] = mapped_column(BigInteger)
    likes: Mapped[int] = mapped_column(BigInteger, default=0)
    comments_count: Mapped[int] = mapped_column(BigInteger, default=0)
    shares: Mapped[int] = mapped_column(BigInteger, default=0)
    video_views : Mapped[int] = mapped_column(BigInteger)

    # calculation helper data
    conversions: Mapped[int] = mapped_column(BigInteger, default=0)
    unit_price: Mapped[float] = mapped_column(Numeric(10,2), default=0)
    campaign_spend: Mapped[float] = mapped_column(Numeric(10,2), default=0)
    clicks: Mapped[int] = mapped_column(Integer, default=0)

    video: Mapped["Video"] = relationship(back_populates="metric")






