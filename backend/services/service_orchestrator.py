# orchestrator.py
from backend.services.scraper import get_video_data
from backend.services.extractor import extract_and_transcribe
from backend.services.audit import predict_absa
from backend.services.data_generator.data_generator import data_generator_azure
from backend.services.data_formatter import data_formatter
import asyncio



async def orchestrate(url: str):

    # 1. Parallel scraping + transcription
    scraped_data, transcript = await asyncio.gather(
        asyncio.to_thread(get_video_data, url),
        asyncio.to_thread(extract_and_transcribe, url)
    )

    comments = [c["text"] for c in scraped_data["comments"] ]
    transcripts = [t["text"] for t in transcript]

    comments_ai_data = await predict_absa(comments)
    transcripts_ai_data = await predict_absa(transcripts)



    synthetic_data = await data_generator_azure(scraped_data, comments_ai_data, transcripts_ai_data)

    ai_data = data_formatter(comments_ai_data, transcripts_ai_data)



    return synthetic_data, scraped_data, ai_data





