"""
app/services/knowledge_service.py — Knowledge base retrieval.

Strategy: keyword-based section scoring.
  - Parse knowledge.md into named sections (split on ## headings).
  - For each user query, score every section by counting query-word matches.
  - Return the top-k sections as context text for the LLM.

Why not vector embeddings?
  The spec explicitly states a simple keyword or embedding search is sufficient
  and discourages setting up a full RAG/vector-DB pipeline for this scope.
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import List, Tuple

from app.config import get_settings


# ─────────────────────────────────────────────────────────────────────────────
# Parse knowledge.md into sections once at startup
# ─────────────────────────────────────────────────────────────────────────────

@lru_cache(maxsize=1)
def _load_sections() -> List[Tuple[str, str]]:
    """Return list of (heading, body) tuples parsed from knowledge.md."""
    path = get_settings().knowledge_file
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    sections: List[Tuple[str, str]] = []
    # Split on ## headings while keeping the heading in captured groups
    parts = re.split(r"(?m)^(## .+)$", text)
    i = 1
    while i < len(parts) - 1:
        heading = parts[i].strip()
        body = parts[i + 1].strip()
        sections.append((heading, body))
        i += 2
    return sections


@lru_cache(maxsize=1)
def get_full_knowledge_base() -> str:
    """Return the raw content of knowledge.md (injected into system prompt)."""
    path = get_settings().knowledge_file
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def search_knowledge(query: str, top_k: int = 3) -> str:
    """
    Score all knowledge-base sections against the query and return the
    most relevant ones as a formatted string.

    Returns an empty string if nothing scored above zero (no relevant content).
    """
    # Normalise query into a set of words
    query_words = set(re.findall(r"\w+", query.lower()))

    scored: List[Tuple[int, str, str]] = []
    for heading, body in _load_sections():
        combined = (heading + " " + body).lower()
        score = sum(1 for w in query_words if w in combined)
        if score > 0:
            scored.append((score, heading, body))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:top_k]

    if not top:
        return ""

    return "\n\n---\n\n".join(f"{h}\n{b}" for _, h, b in top)
