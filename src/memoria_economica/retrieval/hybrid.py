"""Fusión de las dos búsquedas por posición (Reciprocal Rank Fusion)."""

from collections import defaultdict


def fuse(rankings: list[list[int]], constant: int, k: int) -> list[int]:
    """Combina listas ordenadas sin mezclar escalas: cada posición aporta 1/(constante + posición)."""
    scores: dict[int, float] = defaultdict(float)
    for ranking in rankings:
        for position, item in enumerate(ranking, 1):
            scores[item] += 1 / (constant + position)
    return sorted(scores, key=lambda item: (-scores[item], item))[:k]
