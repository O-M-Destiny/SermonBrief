from typing import TypeVar

from app.extraction.models import Announcement, Declaration, PrayerPoint
from app.validation.excerpts import check_excerpt
from app.validation.models import ValidatedItem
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


if __name__ == "__main__":
    sample_segments = [
        CaptionSegment(text="father in the name of jesus", start=1840.0, duration=4.0),
        CaptionSegment(text="open every closed door", start=1844.0, duration=4.0),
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

# docker compose run --rm api python -m app.validation.validator
