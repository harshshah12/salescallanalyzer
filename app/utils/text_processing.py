import re


def clean_transcript(text: str) -> str:
    """Basic transcript cleanup."""
    text = re.sub(r"\s+", " ", text)
    text = text.strip()
    return text


def truncate_for_prompt(text: str, max_chars: int = 12000) -> str:
    """Truncate transcript to fit within prompt limits."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n[transcript truncated]"
