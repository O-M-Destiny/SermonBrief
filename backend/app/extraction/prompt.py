import json
from pathlib import Path

from app.core.logging import get_logger
from app.extraction.models import ExtractionResult

SYSTEM_PROMPT_PATH = Path(__file__).parent / "prompts" / "system.txt"
logger = get_logger(__name__)


def build_system_prompt() -> str:
    template = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")
    schema = json.dumps(ExtractionResult.model_json_schema(), indent=2)
    prompt = template.replace("{schema}", schema)
    logger.info("Built system prompt (%d chars)", len(prompt))
    return prompt


def build_user_prompt(transcript: str) -> str:
    prompt = f"Extract from the following NSPPD livestream transcript:\n\n{transcript}"
    logger.info("Built user prompt (%d chars)", len(prompt))
    return prompt


if __name__ == "__main__":
    system_prompt = build_system_prompt()
    print("System prompt length:", len(system_prompt), "chars")
    print(system_prompt[:400], "...\n")

    sample_transcript = "[1800-1804] good morning nsppd family\n[1840-1844] father in the name of jesus"
    print("User prompt:")
    print(build_user_prompt(sample_transcript))

# docker compose run --rm api python -m app.extraction.prompt
