"""
retriever.py — Simple keyword-based RAG retrieval for PawPal+.

Reads .txt knowledge files from the /data directory and returns the most
relevant paragraphs based on keyword overlap with the user's query.
No external libraries required — pure Python.
"""

import difflib
import re
from pathlib import Path

# Resolve the data directory relative to this file's location
DATA_DIR = Path(__file__).parent.parent / "data"

COMMON_CORRECTIONS = {
    "choclate": "chocolate",
    "choc": "chocolate",
    "vomitng": "vomiting",
    "vommiting": "vomiting",
    "xlyitol": "xylitol",
    "graps": "grapes",
    "raisin": "raisins",
}


def _clean_keyword(word: str) -> str:
    """Normalize query words for matching and typo correction."""
    cleaned = re.sub(r"[^a-z0-9]", "", word.lower())
    return COMMON_CORRECTIONS.get(cleaned, cleaned)


def _has_similar_word(keyword: str, text: str) -> bool:
    """Return True when the paragraph contains a close typo match to the keyword."""
    words = re.findall(r"\w+", text)
    for word in words:
        if keyword == word:
            return True
        ratio = difflib.SequenceMatcher(None, keyword, word).ratio()
        if ratio >= 0.85:
            return True
    return False


def _load_all_paragraphs() -> list:
    """
    Load every .txt file in DATA_DIR and split each into paragraphs.
    Returns a flat list of non-empty paragraph strings.
    """
    paragraphs = []
    for filepath in DATA_DIR.glob("*.txt"):
        text = filepath.read_text(encoding="utf-8")
        # Split on blank lines to get meaningful chunks
        chunks = [chunk.strip() for chunk in text.split("\n\n") if chunk.strip()]
        # Skip pure header lines (e.g., "# Title")
        chunks = [c for c in chunks if not (c.startswith("#") and "\n" not in c)]
        paragraphs.extend(chunks)
    return paragraphs


def retrieve_context(query: str, max_results: int = 3) -> str:
    """
    Find the most relevant knowledge paragraphs for a given query.

    Scores each paragraph by how many query keywords appear in it,
    then returns the top results concatenated as a single string.

    Args:
        query:       The user's pet-care question.
        max_results: Maximum number of paragraphs to return.

    Returns:
        A string of relevant context, or an empty string if nothing matches.
    """
    paragraphs = _load_all_paragraphs()
    if not paragraphs:
        return ""

    # Tokenize query: normalize words and correct simple typos
    keywords = [_clean_keyword(w) for w in query.split() if len(w) > 2]
    keywords = [kw for kw in keywords if kw]
    if not keywords:
        return ""

    # Score paragraphs by exact and fuzzy keyword overlap
    scored = []
    for para in paragraphs:
        para_lower = para.lower()
        score = 0.0
        for kw in keywords:
            if kw in para_lower:
                score += 1.0
            elif _has_similar_word(kw, para_lower):
                score += 0.7
        if score > 0:
            scored.append((score, para))

    if not scored:
        return ""

    scored.sort(key=lambda x: x[0], reverse=True)
    top_chunks = [para for _, para in scored[:max_results]]

    return "\n\n".join(top_chunks)
