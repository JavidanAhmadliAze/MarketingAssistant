import asyncio
import os
import logging
from pprint import pprint

from dotenv import load_dotenv
from googleapiclient.discovery import build
from audit import predict_absa

load_dotenv()

logger = logging.getLogger(__name__)

youtube = build("youtube", "v3", developerKey=os.environ["YOUTUBE_API_KEY"])


def extract_video_id(url: str) -> str:
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0]
    raise ValueError(f"Cannot extract video ID from: {url}")


def get_video_data(url: str) -> dict:

    video_id = extract_video_id(url)

    # ── Video Details ──────────────────────────────────
    video_response = youtube.videos().list(
        part="snippet,statistics,contentDetails",
        id=video_id
    ).execute()

    if not video_response["items"]:
        raise ValueError(f"Video not found: {video_id}")

    video      = video_response["items"][0]
    snippet    = video["snippet"]
    statistics = video["statistics"]
    details    = video["contentDetails"]

    # ── Channel Details ────────────────────────────────
    channel_id       = snippet["channelId"]
    channel_response = youtube.channels().list(
        part="snippet,statistics",
        id=channel_id
    ).execute()

    channel_stat = channel_response["items"][0]["statistics"]

    # ── Top 100 Comments ──────────────────────────────
    comments = []

    try:
        comments_response = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=100,        # top 100 only ✅
            order="relevance"      # most relevant first
        ).execute()

        for item in comments_response["items"]:
            top_comment = item["snippet"]["topLevelComment"]["snippet"]
            comments.append({
                "text":      top_comment["textDisplay"],
                "author":    top_comment["authorDisplayName"],
                "likes":     top_comment["likeCount"],
                "published": top_comment["publishedAt"],
            })

    except Exception as e:
        logger.warning(f"Comments disabled or failed: {e}")

    # ── Build Result ───────────────────────────────────
    return {
        "video_id":            video_id,
        "video_link":          url,
        "video_name":          snippet["title"],
        "description":         snippet["description"],
        "published_at":        snippet["publishedAt"],
        "tags":                snippet.get("tags", []),
        "duration":            details["duration"],

        "views":               int(statistics.get("viewCount", 0)),
        "likes":               int(statistics.get("likeCount", 0)),
        "total_comment_count": int(statistics.get("commentCount", 0)),

        "influencer":          snippet["channelTitle"],
        "channel_id":          channel_id,
        "subscriber_count":    int(channel_stat.get("subscriberCount", 0)),
        "channel_video_count": int(channel_stat.get("videoCount", 0)),
        "channel_view_count":  int(channel_stat.get("viewCount", 0)),

        "comments":            comments,
        "comments_fetched":    len(comments),
    }




if __name__ == '__main__':
    data = get_video_data("https://www.youtube.com/watch?v=1ThNUvaImnw")
    comments = [c["text"] for c in data["comments"]]

    res = asyncio.run(predict_absa(comments))

    # Use pprint instead of print
    pprint(res, indent=4, sort_dicts=False)