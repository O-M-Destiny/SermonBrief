from typing import TypeVar

from app.extraction.models import (
    Announcement,
    Declaration,
    ExtractionResult,
    PrayerPoint,
    Scripture,
)
from app.validation.excerpts import check_excerpt
from app.validation.models import ValidatedItem, ValidatedScripture, ValidationResult
from app.validation.scriptures import check_scripture
from app.youtube.models import CaptionSegment

ExcerptItem = TypeVar("ExcerptItem", PrayerPoint, Declaration, Announcement)


def validate_item(
    item: ExcerptItem,
    segments: list[CaptionSegment],
) -> ValidatedItem[ExcerptItem]:
    end = item.end if isinstance(item, PrayerPoint) else None
    excerpt_check = check_excerpt(item.excerpt, segments, start=item.start, end=end)
    reasons = (
        [f"excerpt: {excerpt_check.reason}"]
        if excerpt_check.status == "flagged"
        else []
    )
    return ValidatedItem(
        item=item,
        status=excerpt_check.status,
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
    ]

    prayer = PrayerPoint(
        text="Father, in the name of Jesus, open every closed door!",
        start=1840.0,
        end=1850.0,
        excerpt="father in the name of jesus open every closed door",
    )
    declaration = Declaration(
        text="This week, my testimony shall not be delayed!",
        start=5400.0,
        excerpt="this week my testimony shall not be delayed",
    )
    fake_announcement = Announcement(
        text="Free dinner on Friday at 5 PM.",
        start=1840.0,
        excerpt="free dinner on friday at 5 pm",
    )

    print("Testing validate_item:")
    for label, sample in [
        ("prayer (real)", prayer),
        ("declaration (real)", declaration),
        ("announcement (fake)", fake_announcement),
    ]:
        checked = validate_item(sample, sample_segments)
        print(f"  {label:20s} -> {checked.status}, reasons={checked.reasons}")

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
        prayer_points=[prayer],
        scriptures=[scripture_samples[0][1], scripture_samples[1][1]],
        declarations=[declaration],
        announcements=[fake_announcement],
    )
    validated = validate_extraction(extraction, sample_segments)
    print(validated.model_dump_json(indent=2))

# docker compose run --rm api python -m app.validation.validator
