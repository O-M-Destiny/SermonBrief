from datetime import date, datetime, timezone
from urllib.parse import parse_qs, urlparse

import httpx

from app.core.logging import log_call
from app.core.settings import settings
from app.youtube.models import VideoInfo

YOUTUBE_CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"
YOUTUBE_PLAYLIST_ITEMS_URL = "https://www.googleapis.com/youtube/v3/playlistItems"
YOUTUBE_VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"


@log_call
def extract_video_id(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.netloc.removeprefix("www.")

    if host == "youtu.be":
        video_id = parsed.path.lstrip("/").split("/")[0]
        if video_id:
            return video_id

    if host in {"youtube.com", "m.youtube.com"}:
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]
            if video_id:
                return video_id

        parts = [part for part in parsed.path.split("/") if part]
        if len(parts) >= 2 and parts[0] in {"live", "shorts", "embed"}:
            return parts[1]

    raise ValueError(f"Could not extract video ID from URL: {url}")


@log_call
def get_video_info(video_id: str) -> VideoInfo:
    response = httpx.get(
        YOUTUBE_VIDEOS_URL,
        params={
            "part": "snippet,liveStreamingDetails",
            "id": video_id,
        },
        headers={"X-Goog-Api-Key": settings.youtube_api_key},
        timeout=10.0,
    )
    response.raise_for_status()

    items = response.json().get("items", [])
    if not items:
        raise ValueError(f"Video not found: {video_id}")

    item = items[0]
    snippet = item["snippet"]
    live_details = item.get("liveStreamingDetails", {})
    has_ended: bool = "actualEndTime" in live_details or (
        not live_details and snippet.get("liveBroadcastContent") == "none"
    )
    published_at = (
        live_details.get("actualStartTime")
        or live_details.get("scheduledStartTime")
        or snippet["publishedAt"]
    )

    return VideoInfo(
        video_id=video_id,
        title=snippet["title"],
        url=f"https://www.youtube.com/watch?v={video_id}",
        published_at=published_at,
        has_ended=has_ended,
    )


@log_call
def get_uploads_playlist_id(channel_handle: str) -> str:
    response = httpx.get(
        YOUTUBE_CHANNELS_URL,
        params={
            "part": "contentDetails",
            "forHandle": channel_handle,
        },
        headers={"X-Goog-Api-Key": settings.youtube_api_key},
        timeout=10.0,
    )
    response.raise_for_status()

    items = response.json().get("items", [])
    if not items:
        raise ValueError(f"Channel not found: {channel_handle}")

    return items[0]["contentDetails"]["relatedPlaylists"]["uploads"]


@log_call
def find_todays_livestream(channel_handle: str = settings.youtube_channel_handle, target_date: date | None = None,) -> VideoInfo | None:
    lookup_date = target_date or datetime.now(timezone.utc).date()
    playlist_id = get_uploads_playlist_id(channel_handle)

    response = httpx.get(
        YOUTUBE_PLAYLIST_ITEMS_URL,
        params={
            "part": "snippet",
            "playlistId": playlist_id,
            "maxResults": 10,
        },
        headers={"X-Goog-Api-Key": settings.youtube_api_key},
        timeout=10.0,
    )
    response.raise_for_status()

    for item in response.json().get("items", []):
        snippet = item["snippet"]
        if "nsppd" not in snippet["title"].lower():
            continue
        video_id = snippet["resourceId"]["videoId"]
        video = get_video_info(video_id)
        if video.published_at.date() == lookup_date:
            return video

    return None


if __name__ == "__main__":
    print("today's livestream (happy path):", find_todays_livestream())
    # sample_urls = [
    #     "https://www.youtube.com/watch?v=gMZ6zPk_jKI",
    #     "https://www.youtube.com/live/gMZ6zPk_jKI?si=abc123",
    #     "https://youtu.be/gMZ6zPk_jKI?si=abc123",
    # ]
    # for sample_url in sample_urls:
    #     print(sample_url, "->", extract_video_id(sample_url))

    # url = extract_video_id(sample_urls[0])
    # video = get_video_info(url)
    # print(video)

    # playlist_id = get_uploads_playlist_id(settings.youtube_channel_handle)
    # print("uploads playlist (happy path):", playlist_id)

    # try:
    #     get_uploads_playlist_id("@thischanneldoesnotexist99999999")
    # except ValueError as exc:
    #     print("uploads playlist (failure path):", exc)

   
    # print(
    #     "no livestream date (none path):",
    #     find_todays_livestream(target_date=date(2020, 1, 1)),
    # )

# docker compose run --rm api python -m app.youtube.video