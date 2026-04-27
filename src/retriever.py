"""
retriever.py — Simple keyword-based RAG retrieval for PawPal+.

Reads .txt knowledge files from the /data directory and returns the most
relevant paragraphs based on keyword overlap with the user's query.
No external libraries required — pure Python.
"""

from pathlib import Path

# Resolve the data directory relative to this file's location
DATA_DIR = Path(__file__).parent.parent / "data"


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

    # Tokenize query: lowercase words longer than 2 characters
    keywords = [w.lower().strip(".,!?") for w in query.split() if len(w) > 2]
    if not keywords:
        return ""

    # Score paragraphs by keyword overlap
    scored = []
    for para in paragraphs:
        para_lower = para.lower()
        score = sum(1 for kw in keywords if kw in para_lower)
        if score > 0:
            scored.append((score, para))

    # Sort descending by score and take the top results
    scored.sort(key=lambda x: x[0], reverse=True)
    top_chunks = [para for _, para in scored[:max_results]]

    return "\n\n".join(top_chunks)
