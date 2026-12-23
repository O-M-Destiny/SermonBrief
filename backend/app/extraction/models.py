from typing import Literal

from pydantic import BaseModel


class PrayerPoint(BaseModel):
    text: str
    start: float
    end: float
    excerpt: str


class Scripture(BaseModel):
    reference: str
    found_by: Literal["stated", "recognised"]
    start: float
    excerpt: str


class Declaration(BaseModel):
    text: str
    start: float
    excerpt: str


class Announcement(BaseModel):
    text: str
    start: float
    excerpt: str


class ExtractionResult(BaseModel):
    prayer_points: list[PrayerPoint]
    scriptures: list[Scripture]
    declarations: list[Declaration]
    announcements: list[Announcement]


if __name__ == "__main__":
    sample_ai_json = """
    {
        "prayer_points": [
            {
                "text": "Father, in the name of Jesus, open every closed door before my family!",
                "start": 1840.0,
                "end": 1875.5,
                "excerpt": "father in the name of jesus open every closed door before my family"
            }
        ],
        "scriptures": [
            {
                "reference": "Isaiah 60:1",
                "found_by": "stated",
                "start": 2100.0,
                "excerpt": "isaiah 60 verse 1 arise shine for thy light is come"
            },
            {
                "reference": "Isaiah 54:17",
                "found_by": "recognised",
                "start": 2450.0,
                "excerpt": "no weapon fashioned against me shall prosper"
            }
        ],
        "declarations": [
            {
                "text": "This week, my testimony shall not be delayed!",
                "start": 5400.0,
                "excerpt": "number one this week my testimony shall not be delayed"
            }
        ],
        "announcements": [
            {
                "text": "Midweek service holds tomorrow at 6 PM WAT.",
                "start": 5800.0,
                "excerpt": "remember our midweek service holds tomorrow 6 pm"
            }
        ]
    }
    """

    result = ExtractionResult.model_validate_json(sample_ai_json)
    print("Prayer points:", len(result.prayer_points), "->", result.prayer_points[0])
    print("Scriptures:", len(result.scriptures), "->", result.scriptures)
    print("Declarations:", len(result.declarations), "->", result.declarations[0])
    print("Announcements:", len(result.announcements), "->", result.announcements[0])

# docker compose run --rm api python -m app.extraction.models
