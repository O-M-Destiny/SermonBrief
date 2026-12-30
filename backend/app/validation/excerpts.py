from typing import Literal

from pydantic import BaseModel

from app.validation.text import count_matching_words, normalize_text
from app.youtube.models import CaptionSegment

Status = Literal["verified", "flagged"]
Reason = Literal[
    "found",
    "empty excerpt",
    "no captions in window",
    "not found in captions",
]

WINDOW_BEFORE_SECONDS = 30.0
WINDOW_AFTER_SECONDS = 60.0
MIN_MATCH_RATIO = 0.8


class ExcerptCheck(BaseModel):
    status: Status
    reason: Reason
    match_ratio: float = 0.0


def get_caption_window(
    segments: list[CaptionSegment],
    start: float,
    end: float | None = None,
) -> str:
    window_start = start - WINDOW_BEFORE_SECONDS
    window_end = (end if end is not None else start) + WINDOW_AFTER_SECONDS

    nearby_texts = [
        segment.text
        for segment in segments
        if segment.start + segment.duration >= window_start
        and segment.start <= window_end
    ]
    return " ".join(nearby_texts)


def check_excerpt(
    excerpt: str,
    segments: list[CaptionSegment],
    start: float,
    end: float | None = None,
) -> ExcerptCheck:
    clean_excerpt = normalize_text(excerpt)
    if not clean_excerpt:
        return ExcerptCheck(status="flagged", reason="empty excerpt")

    clean_window = normalize_text(get_caption_window(segments, start, end))
    if not clean_window:
        return ExcerptCheck(status="flagged", reason="no captions in window")

    matches = count_matching_words(clean_excerpt, clean_window)
    match_ratio = round(matches / len(clean_excerpt.split()), 2)

    if match_ratio < MIN_MATCH_RATIO:
        return ExcerptCheck(
            status="flagged",
            reason="not found in captions",
            match_ratio=match_ratio,
        )

    return ExcerptCheck(status="verified", reason="found", match_ratio=match_ratio)


if __name__ == "__main__":
    sample_segments = [
        CaptionSegment(text="good morning nsppd family", start=1800.0, duration=4.0),
        CaptionSegment(text="father in the name of jesus", start=1840.0, duration=4.0),
        CaptionSegment(text="open every closed door", start=1844.0, duration=4.0),
        CaptionSegment(text="before my family this week", start=1848.0, duration=4.0),
        CaptionSegment(text="remember our midweek service", start=2200.0, duration=4.0),
    ]

    # print("Window around 1840s (no end):")
    # print(" ", repr(get_caption_window(sample_segments, start=1840.0)))

    # print("\nWindow around 1840s-1850s:")
    # print(" ", repr(get_caption_window(sample_segments, start=1840.0, end=1850.0)))

    # print("\nWindow around 5000s (no captions nearby):")
    # print(" ", repr(get_caption_window(sample_segments, start=5000.0)))

    print("\nTesting check_excerpt:")
    samples = [
        ("exact match", "Father, in the name of Jesus, open every closed door!", 1840.0),
        ("slight typo", "father in the name of jesus open every closed doors", 1840.0),
        ("hallucinated", "buy a brand new car before friday morning", 1840.0),
        ("wrong timestamp", "remember our midweek service", 1840.0),
        ("empty window", "father in the name of jesus", 5000.0),
        ("empty excerpt", "   ", 1840.0),
    ]
    for label, excerpt, start in samples:
        result = check_excerpt(excerpt, sample_segments, start=start)
        print(f"  {label:15s} -> {result.status}, {result.reason} ({result.match_ratio})")

# docker compose run --rm api python -m app.validation.excerpts
