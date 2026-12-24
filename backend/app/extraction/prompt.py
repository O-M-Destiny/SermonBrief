import json
from pathlib import Path

from app.extraction.models import ExtractionResult

SYSTEM_PROMPT_PATH = Path(__file__).parent / "prompts" / "system.txt"


def build_system_prompt() -> str:
    template = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")
    schema = json.dumps(ExtractionResult.model_json_schema(), indent=2)
    return template.replace("{schema}", schema)


def build_user_prompt(transcript: str) -> str:
    return f"Extract from the following NSPPD livestream transcript:\n\n{transcript}"


if __name__ == "__main__":
    system_prompt = build_system_prompt()
    print("System prompt length:", len(system_prompt), "chars")
    print(system_prompt[:400], "...\n")

    sample_transcript = "[1800-1804] good morning nsppd family\n[1840-1844] father in the name of jesus"
    print("User prompt:")
    print(build_user_prompt(sample_transcript))

# docker compose run --rm api python -m app.extraction.prompt
