import re

_APOSTROPHES = re.compile(r"['’‘]")
_NON_WORD_CHARACTERS = re.compile(r"[\W_]+")
_REPEATED_PHRASE = re.compile(r"\b(.+?)(?: \1\b)+")


def normalize_text(text: str) -> str:
    modern_spelling = text.lower().replace("æ", "ae")
    without_apostrophes = _APOSTROPHES.sub("", modern_spelling)
    return _NON_WORD_CHARACTERS.sub(" ", without_apostrophes).strip()


def remove_repeats(clean_text: str) -> str:
    return _REPEATED_PHRASE.sub(r"\1", clean_text)


def count_matching_words(spoken: str, verse: str) -> int:
    verse_words = verse.split()
    best_counts = [0] * (len(verse_words) + 1)
    for spoken_word in spoken.split():
        previous_counts = best_counts.copy()
        for position, verse_word in enumerate(verse_words, start=1):
            if spoken_word == verse_word:
                best_counts[position] = previous_counts[position - 1] + 1
            else:
                best_counts[position] = max(
                    previous_counts[position], best_counts[position - 1]
                )
    return best_counts[-1]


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

    print("\nTesting remove_repeats:")
    repeated_samples = [
        "a great door a great door a great door has been opened",
        "this is the day the lord has made this is the day the lord has made",
        "i will overturn overturn overturn it",
        "arise shine for thy light is come",
        "the theme of the day",
    ]
    for sample in repeated_samples:
        print(f"  {sample!r} -> {remove_repeats(sample)!r}")

    print("\nTesting count_matching_words:")
    isaiah_60_1 = normalize_text(
        "Arise, shine; for thy light is come, and the glory of the LORD is risen upon thee."
    )
    john_3_16 = normalize_text(
        "For God so loved the world, that he gave his only begotten Son, that whosoever "
        "believeth in him should not perish, but have everlasting life."
    )
    comparisons = [
        ("whole verse", isaiah_60_1, isaiah_60_1),
        ("part of verse", "arise shine for thy light is come", isaiah_60_1),
        ("reworded", "arise and shine because your light has come", isaiah_60_1),
        ("wrong verse", "arise shine for thy light is come", john_3_16),
        ("wrong order", "come is light thy for shine arise", isaiah_60_1),
        ("nothing said", "", isaiah_60_1),
    ]
    for label, spoken, verse in comparisons:
        matches = count_matching_words(spoken, verse)
        print(f"  {label}: {matches} of {len(spoken.split())} spoken words match")

# docker compose run --rm api python -m app.validation.text
