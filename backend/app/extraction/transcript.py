from app.core.logging import get_logger
from app.youtube.models import CaptionSegment

logger = get_logger(__name__)


def trim_captions(
    segments: list[CaptionSegment],
    start_offset_seconds: float = 1800.0,
) -> list[CaptionSegment]:
    trimmed = [segment for segment in segments if segment.start >= start_offset_seconds]
    logger.info(
        "Kept %d/%d segments after %.1fs",
        len(trimmed),
        len(segments),
        start_offset_seconds,
    )
    return trimmed


def format_transcript(segments: list[CaptionSegment]) -> str:
    lines: list[str] = []
    for segment in segments:
        cleaned_text = " ".join(segment.text.split())
        if not cleaned_text:
            continue
        start = round(segment.start)
        end = round(segment.start + segment.duration)
        lines.append(f"[{start}-{end}] {cleaned_text}")
    formatted = "\n".join(lines)
    logger.info("Formatted %d lines (%d chars)", len(lines), len(formatted))
    return formatted


if __name__ == "__main__":
    sample_segments = [
        CaptionSegment(text="welcome to yesterday replay", start=120.0, duration=4.0),
        CaptionSegment(text="countdown timer music", start=1795.0, duration=4.0),
        CaptionSegment(text="good morning\nnsppd family", start=1800.0, duration=3.5),
        CaptionSegment(text="   ", start=1820.0, duration=1.0),
        CaptionSegment(text="father in the name of jesus", start=1840.0, duration=4.2),
    ]

    trimmed = trim_captions(sample_segments, start_offset_seconds=1800.0)
    print(f"Kept {len(trimmed)} of {len(sample_segments)} segments:")
    for segment in trimmed:
        print(" ", segment)

    print("\nFormatted transcript:")
    print(format_transcript(trimmed))

# docker compose run --rm api python -m app.extraction.transcript
