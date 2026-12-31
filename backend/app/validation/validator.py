from typing import TypeVar

from app.extraction.models import (
    Announcement,
    Declaration,
    ExtractionResult,
    PrayerPoint,
    Scripture,
)
from app.validation.excerpts import check_excerpt, get_caption_window
from app.validation.models import ValidatedItem, ValidatedScripture, ValidationResult
from app.validation.scriptures import check_scripture
from app.validation.text import normalize_text
from app.youtube.models import CaptionSegment

ExcerptItem = TypeVar("ExcerptItem", PrayerPoint, Declaration, Announcement)

TEXT_SUPPORT_RATIO = 0.75


def _is_text_supported(
    text: str,
    segments: list[CaptionSegment],
    start: float,
    end: float | None,
) -> bool:
    text_words = normalize_text(text).split()
    if not text_words:
        return False

    caption_words = set(
        normalize_text(get_caption_window(segments, start=start, end=end)).split()
    )
    if not caption_words:
        return False

    matched = sum(1 for word in text_words if word in caption_words)
    return matched / len(text_words) >= TEXT_SUPPORT_RATIO


def validate_item(
    item: ExcerptItem,
    segments: list[CaptionSegment],
) -> ValidatedItem[ExcerptItem]:
    end = item.end if isinstance(item, PrayerPoint) else None
    excerpt_check = check_excerpt(item.excerpt, segments, start=item.start, end=end)

    reasons: list[str] = []
    if excerpt_check.status == "flagged":
        reasons.append(f"excerpt: {excerpt_check.reason}")

    if isinstance(item, (PrayerPoint, Declaration)) and not _is_text_supported(
        item.text, segments, start=item.start, end=end
    ):
        reasons.append("text: not supported by captions")

    return ValidatedItem(
        item=item,
        status="flagged" if reasons else "verified",
        reasons=reasons,
    )


def validate_scripture(
    scripture: Scripture,
    segments: list[CaptionSegment],
) -> ValidatedScripture:
    excerpt_check = check_excerpt(scripture.excerpt, segments, start=scripture.start)
    kjv_check = check_scripture(scripture)

    reasons: list[str] = []
    if excerpt_check.status == "flagged":
        reasons.append(f"excerpt: {excerpt_check.reason}")
    if kjv_check.status == "flagged":
        reasons.append(f"kjv: {kjv_check.reason}")

    return ValidatedScripture(
        item=scripture,
        status="flagged" if reasons else "verified",
        reasons=reasons,
        kjv_match=kjv_check.reason,
        kjv_text=kjv_check.kjv_text,
    )


def validate_extraction(
    extraction: ExtractionResult,
    segments: list[CaptionSegment],
) -> ValidationResult:
    return ValidationResult(
        prayer_points=[validate_item(item, segments) for item in extraction.prayer_points],
        scriptures=[validate_scripture(item, segments) for item in extraction.scriptures],
        declarations=[validate_item(item, segments) for item in extraction.declarations],
        announcements=[validate_item(item, segments) for item in extraction.announcements],
    )


if __name__ == "__main__":
    sample_segments = [
        CaptionSegment(text="father in the name of jesus", start=1840.0, duration=4.0),
        CaptionSegment(text="open every closed door", start=1844.0, duration=4.0),
        CaptionSegment(text="arise shine for thy light is come", start=2100.0, duration=4.0),
        CaptionSegment(text="this week my testimony shall not be delayed", start=5400.0, duration=4.0),
        CaptionSegment(text="remember our midweek service holds tomorrow 6 pm", start=5800.0, duration=4.0),
    ]

    prayer_real = PrayerPoint(
        text="Father, in the name of Jesus, open every closed door!",
        start=1840.0,
        end=1850.0,
        excerpt="father in the name of jesus open every closed door",
    )
    prayer_invented_text = PrayerPoint(
        text="Lord, send me a brand new car and mansion before Friday!",
        start=1840.0,
        end=1850.0,
        excerpt="father in the name of jesus open every closed door",
    )
    declaration_real = Declaration(
        text="This week, my testimony shall not be delayed!",
        start=5400.0,
        excerpt="this week my testimony shall not be delayed",
    )
    declaration_invented_text = Declaration(
        text="Every business contract across Europe is signed in my favour!",
        start=5400.0,
        excerpt="this week my testimony shall not be delayed",
    )
    announcement_summary = Announcement(
        text="Midweek gathering is scheduled for tomorrow evening at 6:00 PM WAT.",
        start=5800.0,
        excerpt="remember our midweek service holds tomorrow 6 pm",
    )
    fake_announcement = Announcement(
        text="Free dinner on Friday at 5 PM.",
        start=1840.0,
        excerpt="free dinner on friday at 5 pm",
    )

    print("Testing validate_item:")
    for label, sample in [
        ("prayer (real text)", prayer_real),
        ("prayer (invented text)", prayer_invented_text),
        ("declaration (real text)", declaration_real),
        ("declaration (invented)", declaration_invented_text),
        ("announcement (summary)", announcement_summary),
        ("announcement (fake)", fake_announcement),
    ]:
        checked = validate_item(sample, sample_segments)
        print(f"  {label:24s} -> {checked.status}, reasons={checked.reasons}")

    print("\nTesting validate_scripture:")
    scripture_samples = [
        (
            "both pass",
            Scripture(
                reference="Isaiah 60:1",
                found_by="stated",
                start=2100.0,
                excerpt="arise shine for thy light is come",
            ),
        ),
        (
            "wrong verse ref",
            Scripture(
                reference="John 3:16",
                found_by="recognised",
                start=2100.0,
                excerpt="arise shine for thy light is come",
            ),
        ),
        (
            "not in captions",
            Scripture(
                reference="Genesis 1:1",
                found_by="stated",
                start=2100.0,
                excerpt="in the beginning god created the heaven and the earth",
            ),
        ),
        (
            "both fail",
            Scripture(
                reference="Hezekiah 3:1",
                found_by="stated",
                start=2100.0,
                excerpt="something never said anywhere",
            ),
        ),
    ]
    for label, sample in scripture_samples:
        checked = validate_scripture(sample, sample_segments)
        print(
            f"  {label:16s} -> {checked.status}, kjv_match={checked.kjv_match!r}, "
            f"reasons={checked.reasons}"
        )

    print("\nTesting validate_extraction:")
    extraction = ExtractionResult(
        prayer_points=[prayer_real],
        scriptures=[scripture_samples[0][1], scripture_samples[1][1]],
        declarations=[declaration_real],
        announcements=[fake_announcement],
    )
    validated = validate_extraction(extraction, sample_segments)
    print(validated.model_dump_json(indent=2))

# docker compose run --rm api python -m app.validation.validator
