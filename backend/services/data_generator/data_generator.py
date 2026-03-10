from langchain_openai import AzureChatOpenAI
from prompt import kpi_prediction
from langchain.messages import HumanMessage
from backend.schemas.schemas import SyntheticData
from dotenv import load_dotenv
load_dotenv()

import os

AZURE_ENDPOINT = os.getenv("AZURE_API_ENDPOINT")
API_KEY = os.getenv("AZURE_API_KEY")

llm = AzureChatOpenAI(
    azure_deployment="gpt-4o-mini",
    api_version="2024-02-15-preview",
    azure_endpoint=AZURE_ENDPOINT,
    api_key=API_KEY
)

from collections import Counter


# ─────────────────────────────────────────────
# UTILITY — aggregate raw ABSA predictions
# ─────────────────────────────────────────────

def aggregate_absa(comments_ai_data: list[dict], transcript_ai_data: list[dict]) -> dict:
    """
    Input:
        ai_data = [
            {
                "text": "this product is amazing",
                "predictions": [
                    {"span": "product", "polarity": "positive"},
                    {"span": "price",   "polarity": "negative"},
                ]
            },
            ...
        ]

    Output:
        {
            "overall_sentiment": "positive",
            "avg_score": 0.72,
            "top_aspects": ["product", "price", "delivery"],
            "sentiment_breakdown": {
                "positive": 45,
                "negative": 12,
                "neutral": 8
            },
            "total_mentions": 65
        }
    """
    polarity_counts = Counter()
    aspect_counter  = Counter()
    ai_data = comments_ai_data + transcript_ai_data
    for item in ai_data:
        preds = item.get("predictions", [])

        # predictions can be a single dict or a list of dicts
        if isinstance(preds, dict):
            preds = [preds]

        for pred in preds:
            polarity = pred.get("polarity", "neutral").lower()
            span     = pred.get("span", "").lower().strip()

            polarity_counts[polarity] += 1
            if span:
                aspect_counter[span] += 1

    total = sum(polarity_counts.values()) or 1

    # overall sentiment = majority polarity
    overall_sentiment = polarity_counts.most_common(1)[0][0] if polarity_counts else "neutral"

    # avg_score = positive ratio (0.0 → 1.0)
    avg_score = round(polarity_counts.get("positive", 0) / total, 3)

    # top 5 aspects by mention count
    top_aspects = [aspect for aspect, _ in aspect_counter.most_common(5)]

    sentiment_breakdown = {
        "positive": polarity_counts.get("positive", 0),
        "negative": polarity_counts.get("negative", 0),
        "neutral":  polarity_counts.get("neutral",  0),
    }

    return {
        "overall_sentiment":  overall_sentiment,
        "avg_score":          avg_score,
        "top_aspects":        top_aspects,
        "sentiment_breakdown": sentiment_breakdown,
        "total_mentions":     total,
    }



async def data_generator_azure(video_data, comments_ai_data, transcript_ai_data):
    structured_llm = llm.with_structured_output(schema=SyntheticData)

    absa_result = aggregate_absa(comments_ai_data, transcript_ai_data)

    result = await structured_llm.ainvoke([
        HumanMessage(content=kpi_prediction.format(
            url=video_data["video_link"],
            video_views=video_data["views"],
            like_count=video_data["likes"],
            comment_count=video_data["total_comment_count"],
            subscriber_count=video_data["subscriber_count"],
            overall_sentiment=absa_result["overall_sentiment"],
            avg_score=absa_result["avg_score"],
            top_aspects=absa_result["top_aspects"],
            sentiment_breakdown=absa_result["sentiment_breakdown"],
            total_mentions=absa_result["total_mentions"]
        ))
    ])
    return result