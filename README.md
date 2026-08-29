# Social Media Engagement Analytics

Analyzed multi-platform engagement data (Instagram, Twitter/X, YouTube, LinkedIn) to identify which content types and posting times perform best — built around a Python API-ingestion pipeline rather than a single flat dataset.

## The Data

Four simulated API responses, each shaped exactly like that platform's real API returns data (same nesting, same field names):
- `instagram_api_response.json` — Instagram Graph API style
- `twitter_api_response.json` — Twitter/X API v2 style
- `youtube_api_response.json` — YouTube Data API v3 style
- `linkedin_api_response.json` — LinkedIn Marketing API style

720 posts total across all four platforms, spanning 6 months.

*(Live social media APIs require paid developer access and auth tokens, so these responses were generated to match each platform's real documented response structure — the parsing logic in `ingest_social_api_data.py` is written the same way it would be against genuine API output.)*

## What I Did

**API Ingestion (`ingest_social_api_data.py`):**
- Wrote 4 separate parser functions, one per platform, since each API returns data in a different shape (e.g. Twitter nests metrics under `public_metrics.like_count`, LinkedIn under `totalShareStatistics.likeCount`, YouTube returns counts as strings that need casting to int)
- Normalized all four into one unified schema (platform, content_type, posted_at, impressions, likes, comments, shares)
- Engineered `engagement_rate` (engagement ÷ impressions) so platforms/posts with very different reach sizes can be compared fairly
- Extracted `post_hour`, `post_day`, and `post_month` for time-based analysis

**Analysis (`social_media_engagement_analysis.ipynb`):**
- Compared average engagement rate by platform and by content type
- Found the best-performing content type per platform individually
- Built an hour-of-day engagement trend and a day-of-week × hour-of-day heatmap to find the best posting windows
- Tracked monthly engagement rate trend over the 6-month window
- Ranked the top 10 individual posts by engagement rate

## Key Findings

- **Short-form video wins everywhere:** Reels (Instagram) and Shorts (YouTube) post the highest engagement rates of any content type
- **Evenings (6-9 PM) are the strongest posting window** across nearly every platform
- **Instagram has the highest average engagement rate**; LinkedIn the lowest — consistent with LinkedIn's more professional, less impulsive-engagement audience
- Engagement rate shows a mild upward drift across the 6-month window

## Recommendation

Prioritize short-form video content (Reels/Shorts) scheduled in the evening window for maximum reach and engagement efficiency.

## Tools

Python (Pandas, Matplotlib) · JSON/API response parsing · Tableau (dashboard)

## Files

| File | Description |
|---|---|
| `instagram_api_response.json`, `twitter_api_response.json`, `youtube_api_response.json`, `linkedin_api_response.json` | Simulated raw API responses, one per platform |
| `ingest_social_api_data.py` | Parses all 4 API response shapes into one unified CSV |
| `social_media_engagement.csv` | The unified, analysis-ready dataset (output of the ingestion script) |
| `social_media_engagement_analysis.ipynb` | Full analysis notebook — platform/content-type comparison, posting-time heatmap, monthly trend |

## How to Run

1. Install dependencies: `pip install pandas matplotlib jupyter nbformat`
2. Run the ingestion script: `python ingest_social_api_data.py` (regenerates `social_media_engagement.csv` from the 4 JSON files)
3. Open `social_media_engagement_analysis.ipynb` in VS Code (with the Jupyter extension), Google Colab, or Jupyter Notebook/Lab, and Run All
