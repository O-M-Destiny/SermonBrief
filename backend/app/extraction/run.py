import sys

from app.core.logging import get_logger
from app.extraction.base import Extractor
from app.extraction.llms.deepseek import DeepSeekExtractor
from app.extraction.models import ExtractionResult
from app.youtube.captions import fetch_captions, has_captions
from app.youtube.models import CaptionSegment, VideoInfo
from app.youtube.video import find_todays_livestream, get_video_info

logger = get_logger(__name__)


def run_extraction(
    extractor: Extractor,
    video_id: str | None = None,
) -> tuple[VideoInfo, list[CaptionSegment], ExtractionResult]:
    video = get_video_info(video_id) if video_id else find_todays_livestream()
    if video is None:
        raise ValueError("No NSPPD livestream found for today")
    if not video.has_ended:
        raise ValueError(f"Livestream {video.video_id} has not ended yet")
    if not has_captions(video.video_id):
        raise ValueError(f"Captions are not available yet for {video.video_id}")

    segments = fetch_captions(video.video_id)
    logger.info("Fetched %d caption segments for %s", len(segments), video.video_id)
    result = extractor.extract(segments)
    return video, segments, result


if __name__ == "__main__":
    arg_video_id = sys.argv[1] if len(sys.argv) > 1 else None
    video, _segments, result = run_extraction(DeepSeekExtractor(), video_id=arg_video_id)
    print(f"\nTitle: {video.title}")
    print(f"URL: {video.url}\n")
    print(result.model_dump_json(indent=2))

# docker compose run --rm api python -m app.extraction.run
# docker compose run --rm api python -m app.extraction.run qHr9uQnAXVg
