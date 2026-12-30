from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, Field

from app.extraction.models import Announcement, Declaration, PrayerPoint, Scripture

Status = Literal["verified", "flagged"]

ExcerptReason = Literal[
    "found",
    "empty excerpt",
    "no captions in window",
    "not found in captions",
]

MatchResult = Literal["correct", "partial", "paraphrased", "wrong"]
ScriptureReason = MatchResult | Literal["unreadable reference", "not found"]

T = TypeVar("T")


class ExcerptCheck(BaseModel):
    status: Status
    reason: ExcerptReason
    match_ratio: float = 0.0


class CheckedScripture(BaseModel):
    scripture: Scripture
    status: Status
    reason: ScriptureReason
    kjv_text: str | None = None


class ValidatedItem(BaseModel, Generic[T]):
    item: T
    status: Status
    reasons: list[str] = Field(default_factory=list)


class ValidatedScripture(ValidatedItem[Scripture]):
    kjv_match: ScriptureReason | None = None
    kjv_text: str | None = None


class ValidationResult(BaseModel):
    prayer_points: list[ValidatedItem[PrayerPoint]]
    scriptures: list[ValidatedScripture]
    declarations: list[ValidatedItem[Declaration]]
    announcements: list[ValidatedItem[Announcement]]
    declarations_count_ok: bool
    declarations_count_reason: str | None = None


if __name__ == "__main__":
    prayer = ValidatedItem[PrayerPoint](
        item=PrayerPoint(
            text="Father, in the name of Jesus, open every closed door!",
            start=1840.0,
            end=1875.5,
            excerpt="father in the name of jesus open every closed door",
        ),
        status="verified",
    )
    scripture = ValidatedScripture(
        item=Scripture(
            reference="John 3:16",
            found_by="recognised",
            start=2100.0,
            excerpt="arise shine for thy light is come",
        ),
        status="flagged",
        reasons=["kjv: wrong"],
        kjv_match="wrong",
        kjv_text="For God so loved the world, that he gave his only begotten Son...",
    )
    declaration = ValidatedItem[Declaration](
        item=Declaration(
            text="This week, my testimony shall not be delayed!",
            start=5400.0,
            excerpt="this week my testimony shall not be delayed",
        ),
        status="verified",
    )
    announcement = ValidatedItem[Announcement](
        item=Announcement(
            text="Midweek service holds tomorrow at 6 PM WAT.",
            start=5800.0,
            excerpt="remember our midweek service holds tomorrow 6 pm",
        ),
        status="flagged",
        reasons=["excerpt: not found in captions"],
    )

    result = ValidationResult(
        prayer_points=[prayer],
        scriptures=[scripture],
        declarations=[declaration],
        announcements=[announcement],
        declarations_count_ok=False,
        declarations_count_reason="expected 7 declarations, got 1",
    )
    print(result.model_dump_json(indent=2))

# docker compose run --rm api python -m app.validation.models
