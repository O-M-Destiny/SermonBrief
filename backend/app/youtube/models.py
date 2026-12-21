from datetime import datetime
from pydantic import BaseModel


class VideoInfo(BaseModel):
    video_id: str
    title: str
    url: str
    published_at: datetime
    has_ended: bool


class CaptionSegment(BaseModel):
    text: str
    start: float
    duration: float


if __name__ == "__main__":
    video = VideoInfo(
        video_id="dQw4w9WgXcQ",
        title="NSPPD 16TH DECEMBER 2026 || LIVE",
        url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        published_at="2026-12-16T06:00:00Z",
        has_ended=True,
    )
    print(video)

    segment = CaptionSegment(
        text="Lord, we thank you for a new day.",
        start=12.5,
        duration=4.2,
    )
    print(segment)

# docker compose run --rm api python -m app.youtube.models
# python -m backend.app.youtube.models