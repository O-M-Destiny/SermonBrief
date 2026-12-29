from typing import Literal

from pydantic import BaseModel

from app.extraction.models import Scripture
from app.validation.kjv import lookup_verses, parse_reference
from app.validation.text import count_matching_words, normalize_text, remove_repeats

MatchResult = Literal["correct", "partial", "paraphrased", "wrong"]
Status = Literal["verified", "flagged"]
Reason = MatchResult | Literal["unreadable reference", "not found"]

NEARLY_ALL_WORDS = 0.85
ENOUGH_WORDS = 0.5


class CheckedScripture(BaseModel):
    scripture: Scripture
    status: Status
    reason: Reason
    kjv_text: str | None = None


def classify_match(spoken: str, verse: str) -> MatchResult:
    spoken_words = remove_repeats(normalize_text(spoken))
    verse_words = remove_repeats(normalize_text(verse))
    if not spoken_words or not verse_words:
        return "wrong"

    matches = count_matching_words(spoken_words, verse_words)
    share_of_spoken = matches / len(spoken_words.split())
    share_of_verse = matches / len(verse_words.split())

    if share_of_spoken < ENOUGH_WORDS:
        return "wrong"
    if share_of_spoken < NEARLY_ALL_WORDS:
        return "paraphrased"
    if share_of_verse < NEARLY_ALL_WORDS:
        return "partial"
    return "correct"


def check_scripture(scripture: Scripture) -> CheckedScripture:
    reference = parse_reference(scripture.reference)
    if reference is None:
        return CheckedScripture(
            scripture=scripture, status="flagged", reason="unreadable reference"
        )

    kjv_text = lookup_verses(reference)
    if kjv_text is None:
        return CheckedScripture(scripture=scripture, status="flagged", reason="not found")

    match = classify_match(scripture.excerpt, kjv_text)
    return CheckedScripture(
        scripture=scripture,
        status="flagged" if match == "wrong" else "verified",
        reason=match,
        kjv_text=kjv_text,
    )


if __name__ == "__main__":
    isaiah_60_1 = (
        "Arise, shine; for thy light is come, and the glory of the LORD is risen upon thee."
    )
    john_3_16 = (
        "For God so loved the world, that he gave his only begotten Son, that whosoever "
        "believeth in him should not perish, but have everlasting life."
    )
    print("Testing classify_match:")
    samples = [
        ("correct", isaiah_60_1.lower(), isaiah_60_1),
        ("partial", "arise shine for thy light is come", isaiah_60_1),
        ("paraphrased", "arise and shine because your light has come", isaiah_60_1),
        (
            "paraphrased",
            "a great door a great door a great door has been opened",
            "For a great door and effectual is opened unto me, and there are many adversaries.",
        ),
        ("wrong", "arise shine for thy light is come", john_3_16),
        ("wrong", "", isaiah_60_1),
    ]
    for expected, spoken, verse in samples:
        print(f"  expected {expected}, got {classify_match(spoken, verse)}")

    print("\nTesting check_scripture:")
    references = ["Isaiah 60:1", "Psalm 23:1", "Isaiah 99:1", "Isaiah chapter 60"]
    for sample_reference in references:
        checked = check_scripture(
            Scripture(
                reference=sample_reference,
                found_by="recognised",
                start=1900.0,
                excerpt="arise shine for thy light is come",
            )
        )
        print(f"  {sample_reference} -> {checked.status}, {checked.reason}")
        print(f"    KJV: {checked.kjv_text}")

# docker compose run --rm api python -m app.validation.scriptures
