"""Sample snippet for testing ctxpack and Visual Cards Studio."""

from __future__ import annotations


def chunk_text(text: str, max_len: int = 120) -> list[str]:
    """Split text into clean chunks without breaking words unnecessarily."""
    words = text.split()
    chunks: list[str] = []
    current: list[str] = []
    size = 0

    for word in words:
        extra = len(word) + (1 if current else 0)
        if current and size + extra > max_len:
            chunks.append(" ".join(current))
            current = [word]
            size = len(word)
        else:
            current.append(word)
            size += extra

    if current:
        chunks.append(" ".join(current))
    return chunks


if __name__ == "__main__":
    demo = "Zero-dependency local tools make everyday AI workflows faster, safer, and easier to share."
    for idx, piece in enumerate(chunk_text(demo, max_len=40), start=1):
        print(f"[{idx}] {piece}")
