from setfit import AbsaModel
from collections import Counter
import asyncio
import logging
import os
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)

ABSA_ASPECT_PATH=os.getenv("ABSA_ASPECT_PATH")
ABSA_POLARITY_PATH=os.getenv("ABSA_POLARITY_PATH")

model = AbsaModel.from_pretrained(model_id=ABSA_ASPECT_PATH, polarity_model_id=ABSA_POLARITY_PATH)



logger.info("Model loaded")

import re
import html


def clean_text(raw_text: str) -> str:
    # 1. Unescape HTML entities (e.g., &lt;3 becomes <3)
    text = html.unescape(raw_text)

    # 2. Remove HTML tags (e.g., <br>, <a href="...">)
    text = re.sub(r'<[^>]+>', ' ', text)

    # 3. Remove URLs (http/https links)
    text = re.sub(r'https?://\S+', '', text)

    # 4. Remove extra whitespace and newlines
    text = re.sub(r'\s+', ' ', text).strip()

    return text

def chunk_list(lst, n):

    for i in range(0, len(lst), n):
        yield lst[i:i + n]

def _predict_sync(texts: list[str]) -> list[dict]:

    batch_size = 16
    all_preds = []

    for batch in chunk_list(texts, batch_size):
        batch_preds = model.predict(batch)
        all_preds.extend(batch_preds)

    results = []
    for text, preds in zip(texts, all_preds):
        results.append({
            "text":  clean_text(text),
            "predictions": [p for p in preds ],
        })
    return results


async def predict_absa(text: list) -> list[dict]:
    """
    The main entry point for your FastAPI/Backend.
    Standardizes input and runs inference in a separate thread to prevent blocking.
    """

    # Offload heavy CPU/Model work to a thread
    detailed_results = await asyncio.to_thread(_predict_sync, text)

    return detailed_results