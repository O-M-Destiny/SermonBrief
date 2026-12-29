from functools import lru_cache
import json
from pathlib import Path
import re
from typing import NamedTuple

from app.core.logging import get_logger

KJV_PATH = Path(__file__).parent / "data" / "kjv.json"
BibleData = dict[str, list[list[str]]]

_REFERENCE_PATTERN = re.compile(
    r"^\s*(.+?)\s+(\d+)\s*:\s*(\d+)(?:\s*[-–—]\s*(\d+))?\s*$"
)
_BOOK_PREFIXES = {
    "1st": "1",
    "2nd": "2",
    "3rd": "3",
    "first": "1",
    "second": "2",
    "third": "3",
    "i": "1",
    "ii": "2",
    "iii": "3",
}
_BOOK_ALIASES = {
    "psalm": "psalms",
    "revelations": "revelation",
    "song of songs": "song of solomon",
    "songs of solomon": "song of solomon",
    "proverb": "proverbs",
}

logger = get_logger(__name__)


class ParsedReference(NamedTuple):
    book: str
    chapter: int
    start_verse: int
    end_verse: int


@lru_cache(maxsize=1)
def load_kjv() -> BibleData:
    raw_books = json.loads(KJV_PATH.read_text(encoding="utf-8-sig"))
    bible: BibleData = {
        book["name"].lower(): book["chapters"]
        for book in raw_books
    }
    logger.info("Loaded KJV Bible (%d books)", len(bible))
    return bible


def _normalize_book_name(raw_book: str) -> str:
    cleaned = " ".join(raw_book.lower().replace(".", "").split())
    parts = cleaned.split(" ", maxsplit=1)
    if len(parts) == 2 and parts[0] in _BOOK_PREFIXES:
        cleaned = f"{_BOOK_PREFIXES[parts[0]]} {parts[1]}"
    return _BOOK_ALIASES.get(cleaned, cleaned)


def parse_reference(reference: str) -> ParsedReference | None:
    match = _REFERENCE_PATTERN.match(reference)
    if not match:
        return None

    raw_book, chapter_str, start_str, end_str = match.groups()
    chapter = int(chapter_str)
    start_verse = int(start_str)
    end_verse = int(end_str) if end_str else start_verse

    if chapter < 1 or start_verse < 1 or end_verse < start_verse:
        return None

    book = _normalize_book_name(raw_book)
    return ParsedReference(book, chapter, start_verse, end_verse)


def lookup_verses(reference: ParsedReference) -> str | None:
    chapters = load_kjv().get(reference.book, [])
    if reference.chapter > len(chapters):
        return None

    verses = chapters[reference.chapter - 1]
    if reference.end_verse > len(verses):
        return None

    return " ".join(verses[reference.start_verse - 1 : reference.end_verse])


if __name__ == "__main__":
    bible = load_kjv()
    print("Books loaded:", len(bible))
    print("Genesis 1:1 ->", bible["genesis"][0][0])
    print("Isaiah 60:1 ->", bible["isaiah"][59][0])

    print("\nTesting parse_reference:")
    samples = [
        "Isaiah 60:1",
        "Psalm 23:1-3",
        "1 John 4:4",
        "II Corinthians 5:17",
        "Revelations 12:11",
        "Song of Songs 2:1",
        "the Bible",
        "Isaiah 60:5-2",
    ]
    for sample in samples:
        print(f"  {sample!r} -> {parse_reference(sample)}")

    print("\nTesting lookup_verses:")
    lookup_samples = [
        "Isaiah 60:1",
        "Psalm 23:1-3",
        "Revelation 22:21",
        "Psalm 23:1-50",
        "Isaiah 60:99",
        "Isaiah 99:1",
        "Hezekiah 3:2",
    ]
    for sample in lookup_samples:
        parsed = parse_reference(sample)
        print(f"  {sample!r} -> {lookup_verses(parsed) if parsed else 'unreadable'}")

# docker compose run --rm api python -m app.validation.kjv
