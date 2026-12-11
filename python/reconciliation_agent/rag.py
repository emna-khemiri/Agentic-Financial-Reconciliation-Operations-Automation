from __future__ import annotations

import re
from dataclasses import dataclass

import psycopg


@dataclass
class PolicySnippet:
    title: str
    category: str
    content: str
    score: float


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def retrieve_policies(conn: psycopg.Connection, query: str, limit: int = 3) -> list[PolicySnippet]:
    """Lightweight keyword RAG over policy documents (no vector DB required for demo)."""
    rows = conn.execute(
        "SELECT title, category, content FROM policy_documents ORDER BY id"
    ).fetchall()
    query_tokens = _tokenize(query)
    scored: list[PolicySnippet] = []
    for row in rows:
        doc_tokens = _tokenize(f"{row['title']} {row['category']} {row['content']}")
        overlap = len(query_tokens & doc_tokens)
        if overlap:
            scored.append(
                PolicySnippet(
                    title=row["title"],
                    category=row["category"],
                    content=row["content"],
                    score=overlap / max(len(query_tokens), 1),
                )
            )
    scored.sort(key=lambda s: s.score, reverse=True)
    return scored[:limit]


def format_policy_context(snippets: list[PolicySnippet]) -> str:
    if not snippets:
        return "No matching policy documents found."
    parts = [f"- {s.title} ({s.category}): {s.content}" for s in snippets]
    return "Relevant policies:\n" + "\n".join(parts)
