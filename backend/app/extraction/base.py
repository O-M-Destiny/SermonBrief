from typing import Protocol, runtime_checkable

from app.extraction.models import ExtractionResult
from app.youtube.models import CaptionSegment


@runtime_checkable
class Extractor(Protocol):
    def extract(self, segments: list[CaptionSegment]) -> ExtractionResult: ...


if __name__ == "__main__":
    class DummyExtractor:
        def extract(self, segments: list[CaptionSegment]) -> ExtractionResult:
            return ExtractionResult(
                prayer_points=[],
                scriptures=[],
                declarations=[],
                announcements=[],
            )

    class NotAnExtractor:
        pass

    dummy = DummyExtractor()
    broken = NotAnExtractor()

    print("DummyExtractor is Extractor:", isinstance(dummy, Extractor))
    print("NotAnExtractor is Extractor:", isinstance(broken, Extractor))
    print("Dummy result:", dummy.extract([]))

# docker compose run --rm api python -m app.extraction.base

