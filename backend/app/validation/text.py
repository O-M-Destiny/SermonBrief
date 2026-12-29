import re

_APOSTROPHES = re.compile(r"['’‘]")
_NON_WORD_CHARACTERS = re.compile(r"[\W_]+")


def normalize_text(text: str) -> str:
    modern_spelling = text.lower().replace("æ", "ae")
    without_apostrophes = _APOSTROPHES.sub("", modern_spelling)
    return _NON_WORD_CHARACTERS.sub(" ", without_apostrophes).strip()


if __name__ == "__main__":
    print("Testing normalize_text:")
    samples = [
        "Arise, shine; for thy light is come",
        "arise shine for thy light is come",
        "The LORD is my shepherd;  I shall NOT want.",
        "for his name’s sake",
        "for his name's sake",
        "arise\nshine",
        "Render therefore unto Cæsar",
        "...",
    ]
    for sample in samples:
        print(f"  {sample!r} -> {normalize_text(sample)!r}")

# docker compose run --rm api python -m app.validation.text
