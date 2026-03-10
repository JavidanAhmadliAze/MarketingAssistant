from contextlib import asynccontextmanager, contextmanager
from backend.models.db_model import Base
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

# crash immediately if missing ✅
ASYNC_DATABASE_URL = os.environ["DATABASE_URL"]
SYNC_DATABASE_URL  = ASYNC_DATABASE_URL.replace(
    "postgresql+asyncpg",
    "postgresql+psycopg2"
)

# async — for FastAPI
engine = create_async_engine(
    url=ASYNC_DATABASE_URL,
    pool_size=10,
    max_overflow=20,        # add this
    pool_pre_ping=True,     # add this — checks connection health
)
async_session_maker = async_sessionmaker(
    engine,
    expire_on_commit=False
)

# sync — for Celery
sync_engine = create_engine(
    url=SYNC_DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)
SessionLocalSync = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=sync_engine
)

async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# async session — for FastAPI
async def get_async_session():
    async with async_session_maker() as session:
        yield session

get_async_session_context = asynccontextmanager(get_async_session)
