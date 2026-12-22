import sys

import httpx

from app.core.logging import log_call
from app.core.settings import settings
from app.youtube.models import CaptionSegment

YOUTUBE_CAPTIONS_URL = "https://www.googleapis.com/youtube/v3/captions"
SUPADATA_TRANSCRIPT_URL = "https://api.supadata.ai/v1/transcript"


@log_call
def has_captions(video_id: str, language: str = "en") -> bool:
    response = httpx.get(
        YOUTUBE_CAPTIONS_URL,
        params={
            "part": "snippet",
            "videoId": video_id,
        },
        headers={"X-Goog-Api-Key": settings.youtube_api_key},
        timeout=10.0,
    )
    response.raise_for_status()

    for item in response.json().get("items", []):
        snippet = item.get("snippet", {})
        track_lang = snippet.get("language", "")
        if (track_lang == language or track_lang.startswith(f"{language}-")) and (
            snippet.get("status") == "serving"
        ):
            return True

    return False


@log_call
def fetch_captions(video_id: str, language: str = "en") -> list[CaptionSegment]:
    response = httpx.get(
        SUPADATA_TRANSCRIPT_URL,
        params={
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "lang": language,
            "mode": "native",
            "text": "false",
        },
        headers={"x-api-key": settings.supadata_api_key},
        timeout=30.0,
    )
    if response.status_code == 206:
        raise ValueError(
            f"Captions not available for video {video_id}: {response.text}"
        )
    response.raise_for_status()

    data = response.json()
    returned_lang = data.get("lang", "")
    if returned_lang != language and not returned_lang.startswith(f"{language}-"):
        raise ValueError(
            f"Expected {language!r} captions for video {video_id}, got {returned_lang!r}"
        )

    content = data.get("content") or []
    if not content:
        raise ValueError(f"Empty captions returned for video: {video_id}")

    return [
        CaptionSegment(
            text=item["text"],
            start=item["offset"] / 1000.0,
            duration=item["duration"] / 1000.0,
        )
        for item in content
    ]


if __name__ == "__main__":
    video_id = sys.argv[1] if len(sys.argv) > 1 else "gMZ6zPk_jKI"
    print(f"has_captions({video_id!r}, 'en'):", has_captions(video_id, "en"))
    # print(f"has_captions({video_id!r}, 'fr'):", has_captions(video_id, "fr"))

    segments = fetch_captions(video_id)
    print(f"fetch_captions({video_id!r}): {len(segments)} segments")
    for segment in segments[:3]:
        print(" ", segment)

# docker compose run --rm api python -m app.youtube.captions
