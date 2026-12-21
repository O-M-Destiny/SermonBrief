import sys

from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    YouTubeTranscriptApi,
)

from app.core.logging import log_call
from app.youtube.models import CaptionSegment


@log_call
def has_captions(video_id: str, language: str = "en") -> bool:
    try:
        transcript_list = YouTubeTranscriptApi().list(video_id)
        transcript_list.find_transcript([language])
        return True
    except (NoTranscriptFound, TranscriptsDisabled):
        return False


@log_call
def fetch_captions(video_id: str, language: str = "en") -> list[CaptionSegment]:
    transcript = YouTubeTranscriptApi().fetch(video_id, languages=[language])
    return [
        CaptionSegment(
            text=snippet.text,
            start=snippet.start,
            duration=snippet.duration,
        )
        for snippet in transcript
    ]


if __name__ == "__main__":
    video_id = sys.argv[1] if len(sys.argv) > 1 else "gMZ6zPk_jKI"
    print(f"has_captions({video_id!r}):", has_captions(video_id))

    segments = fetch_captions(video_id)
    print(f"fetch_captions({video_id!r}): {len(segments)} segments")
    for segment in segments[:3]:
        print(" ", segment)

# docker compose run --rm api python -m app.youtube.captions