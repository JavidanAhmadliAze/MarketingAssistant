import asyncio
import logging
import uuid
from backend.celery_app import celery_app as app
from backend.db import SessionLocalSync
from backend.services.service_orchestrator import orchestrate
from backend.repositories.audit_repository import AuditRepositorySync


logger = logging.getLogger(__name__)


@app.task(bind=True, name="run_full_video_audit")
def run_full_video_audit(self, influencer_id: uuid.UUID, video_id: int, url: str):
    """
    Sync Wrapper for Async Logic.
    """

    # Create a local function to handle the async part
    async def _execute():
        synthetic_data, scraped_data, ai_data = await orchestrate(url)
        logger.info(f"SYNTHETIC: {synthetic_data}")
        await asyncio.to_thread(
            persist_audit_results,
            video_id, scraped_data, synthetic_data, ai_data
        )
        return {"status": "success", "video_id": video_id}

    try:
        # ✅ We use asyncio.run to block until the async work is DONE
        # This returns real DATA to Celery, not a COROUTINE.
        return asyncio.run(_execute())

    except Exception as exc:
        logger.error(f"Audit failed for video {video_id}: {exc}", exc_info=True)
        run_cleanup(influencer_id, video_id)  # Call directly, no need for to_thread here
        raise exc

def persist_audit_results(video_id, scraped_data, synthetic_data, ai_data):
    """Sync wrapper for the Repository finalize call."""
    with SessionLocalSync() as db:
        repo = AuditRepositorySync(db)
        repo.finalize_video_audit(video_id, scraped_data, synthetic_data, ai_data)

def run_cleanup(influencer_id, video_id):
    """Sync wrapper for the Repository cleanup call."""
    with SessionLocalSync() as db:
        repo = AuditRepositorySync(db)
        repo.clean_up_failed_audit(influencer_id, video_id)
