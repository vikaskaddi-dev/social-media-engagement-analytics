"""
Ingestion pipeline: parses 4 differently-shaped API responses into one
unified, analysis-ready table.

This is the core "API" skill for this project -- each platform's real API
returns data in its own structure (different field names, different nesting),
so a real ingestion job has to normalize them before any analysis is possible.
"""
import json
from pathlib import Path
import pandas as pd


def load_instagram(path):
    with open(path, encoding="utf-8-sig") as f:
        raw = json.load(f)
    rows = []
    for post in raw["data"]:
        rows.append({
            "platform": "Instagram",
            "post_id": post["id"],
            "content_type": post["content_type"],
            "posted_at": post["created_time"],
            "impressions": post["insights"]["impressions"],
            "likes": post["insights"]["likes"],
            "comments": post["insights"]["comments"],
            "shares": post["insights"]["shares"],
        })
    return pd.DataFrame(rows)


def load_twitter(path):
    with open(path, encoding="utf-8-sig") as f:
        raw = json.load(f)
    rows = []
    for post in raw["data"]:
        m = post["public_metrics"]
        rows.append({
            "platform": "Twitter/X",
            "post_id": post["id"],
            "content_type": post["text_type"],
            "posted_at": post["created_at"],
            "impressions": m["impression_count"],
            "likes": m["like_count"],
            "comments": m["reply_count"],
            "shares": m["retweet_count"],
        })
    return pd.DataFrame(rows)


def load_youtube(path):
    with open(path, encoding="utf-8-sig") as f:
        raw = json.load(f)
    rows = []
    for item in raw["items"]:
        stats = item["statistics"]
        rows.append({
            "platform": "YouTube",
            "post_id": item["id"]["videoId"],
            "content_type": item["snippet"]["categoryLabel"],
            "posted_at": item["snippet"]["publishedAt"],
            "impressions": int(stats["viewCount"]),
            "likes": int(stats["likeCount"]),
            "comments": int(stats["commentCount"]),
            "shares": 0,  # YouTube Data API doesn't expose a share count
        })
    return pd.DataFrame(rows)


def load_linkedin(path):
    with open(path, encoding="utf-8-sig") as f:
        raw = json.load(f)
    rows = []
    for el in raw["elements"]:
        s = el["totalShareStatistics"]
        rows.append({
            "platform": "LinkedIn",
            "post_id": el["shareId"],
            "content_type": el["mediaType"],
            "posted_at": el["createdAt"],
            "impressions": s["impressionCount"],
            "likes": s["likeCount"],
            "comments": s["commentCount"],
            "shares": s["shareCount"],
        })
    return pd.DataFrame(rows)


def build_unified_dataset(data_dir=None):
    if data_dir is None:
        data_dir = Path(__file__).resolve().parent
    else:
        data_dir = Path(data_dir)

    dfs = [
        load_instagram(data_dir / "instagram_api_response.json"),
        load_twitter(data_dir / "twitter_api_response.json"),
        load_youtube(data_dir / "youtube_api_response.json"),
        load_linkedin(data_dir / "linkedin_api_response.json"),
    ]
    df = pd.concat(dfs, ignore_index=True)

    df["posted_at"] = pd.to_datetime(df["posted_at"])
    df["engagement"] = df["likes"] + df["comments"] + df["shares"]
    df["engagement_rate"] = (df["engagement"] / df["impressions"]).round(4)
    df["post_hour"] = df["posted_at"].dt.hour
    df["post_day"] = df["posted_at"].dt.day_name()
    df["post_month"] = df["posted_at"].dt.tz_convert(None).dt.to_period("M").astype(str)

    return df


if __name__ == "__main__":
    df = build_unified_dataset()
    output_path = Path(__file__).resolve().parent / "social_media_engagement.csv"
    df.to_csv(output_path, index=False)
    print(f"Unified dataset: {df.shape[0]} posts across {df['platform'].nunique()} platforms")
    print(df.groupby("platform")["post_id"].count())
    print()
    print(df.head())
