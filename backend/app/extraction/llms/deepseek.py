import httpx

from app.core.logging import get_logger, log_call
from app.core.settings import settings
from app.extraction.models import ExtractionResult
from app.extraction.prompt import build_system_prompt, build_user_prompt
from app.extraction.transcript import format_transcript, trim_captions
from app.youtube.models import CaptionSegment

DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
logger = get_logger(__name__)


class DeepSeekExtractor:
    def __init__(self, api_key: str | None = None, model: str | None = None,
        start_offset_seconds: float | None = None,
    ) -> None:
        self.api_key = api_key or settings.deepseek_api_key
        self.model = model or settings.deepseek_model
        self.start_offset_seconds = (
            settings.caption_start_offset_seconds
            if start_offset_seconds is None
            else start_offset_seconds
        )

    @log_call
    def extract(self, segments: list[CaptionSegment]) -> ExtractionResult:
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY is not set")

        trimmed = trim_captions(segments, self.start_offset_seconds)
        transcript = format_transcript(trimmed)
        if not transcript:
            raise ValueError("No captions remaining after trimming")

        response = httpx.post(
            DEEPSEEK_API_URL,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "max_tokens": 64000,
                "thinking": {"type": "enabled"},
                "reasoning_effort": "low",
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": build_system_prompt()},
                    {"role": "user", "content": build_user_prompt(transcript)},
                ],
            },
            timeout=300.0,
        )
        response.raise_for_status()

        data = response.json()
        usage = data.get("usage", {})
        logger.info(
            "DeepSeek usage: prompt_tokens=%s completion_tokens=%s",
            usage.get("prompt_tokens"),
            usage.get("completion_tokens"),
        )

        choice = data["choices"][0]
        if choice["finish_reason"] != "stop":
            raise ValueError(f"DeepSeek stopped early: {choice['finish_reason']}")

        content = choice["message"]["content"]
        result = ExtractionResult.model_validate_json(content)
        logger.info(
            "Extracted prayer_points=%d scriptures=%d declarations=%d announcements=%d",
            len(result.prayer_points),
            len(result.scriptures),
            len(result.declarations),
            len(result.announcements),
        )
        return result


if __name__ == "__main__":
    sample_segments = [
        CaptionSegment(text="previous live replay welcome", start=300.0, duration=4.0),
        CaptionSegment(
            text="say father in the name of jesus every closed door before my family open by fire",
            start=1840.0,
            duration=6.0,
        ),
        CaptionSegment(
            text="open your bible to isaiah 60 verse 1 arise shine for thy light is come",
            start=1900.0,
            duration=5.0,
        ),
        CaptionSegment(
            text="no weapon fashioned against you shall prosper",
            start=1950.0,
            duration=4.0,
        ),
        CaptionSegment(
            text="declaration number one this week your testimony shall not be delayed",
            start=2000.0,
            duration=5.0,
        ),
        CaptionSegment(
            text="remember our midweek service holds tomorrow at 6 pm",
            start=2060.0,
            duration=4.0,
        ),
    ]

    extractor = DeepSeekExtractor()
    result = extractor.extract(sample_segments)
    print(result)
    # print(result.model_dump_json(indent=2))

# docker compose run --rm api python -m app.extraction.llms.deepseek
