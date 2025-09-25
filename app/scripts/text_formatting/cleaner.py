import unicodedata

def clean_llm_output(text: str) -> str:
    """
    Cleans a string to remove hidden or non-standard Unicode characters.

    This function is designed to sanitize text, such as output from an LLM,
    by removing characters that could be used for watermarking or tracking.

    The process involves two main steps:
    1.  NFKC Normalization: Aggressively standardizes characters to their
        common equivalents. This handles many homoglyphs, special spaces,
        and ligatures.
    2.  Character Filtering: Removes remaining zero-width characters and
        other non-printing control characters.

    Args:
        text: The input string to clean.

    Returns:
        A sanitized version of the string.
    """
    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    # Step 1: Apply NFKC normalization.
    # This is an aggressive normalization that converts many characters
    # to their simpler ASCII/Latin equivalents.
    normalized_text = unicodedata.normalize('NFKC', text)

    # Step 2: Remove remaining zero-width and control characters.
    # We iterate through the normalized string and build a new one,
    # keeping only the "safe" characters.
    cleaned_chars = []
    for char in normalized_text:
        # Get the Unicode category of the character.
        category = unicodedata.category(char)

        # Keep printable characters (Letters, Numbers, Punctuation, Symbols, standard Space)
        # and explicitly allow newline and tab characters.
        # This filters out control characters (Cc), format characters like
        # zero-width spaces (Cf), and others (Co, Cs, Cn).
        if category.startswith(('L', 'N', 'P', 'S', 'Z')) or char in ('\n', '\t'):
            cleaned_chars.append(char)

    return "".join(cleaned_chars)

if __name__ == '__main__':
    # --- USAGE EXAMPLE ---
    original_text = "He‎llo W​orld! This is a test with a Cyrillic 'а' and a ligature 'ﬁ'."
    cleaned_text = clean_llm_output(original_text)

    print(f"Original: '{original_text}' (Length: {len(original_text)})")
    print(f"Cleaned:  '{cleaned_text}' (Length: {len(cleaned_text)})")

    # Example with a zero-width space (U+200B) between 'W' and 'o'
    tricky_text = "Hello W\u200bor\u200cld"
    print(f"\nOriginal: '{tricky_text}' (Length: {len(tricky_text)})")
    print(f"Cleaned:  '{clean_llm_output(tricky_text)}' (Length: {len(clean_llm_output(tricky_text))})")
