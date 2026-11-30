"""Búsqueda por palabras con BM25."""

import math
from collections import Counter
from dataclasses import dataclass

from memoria_economica.text import tokenize


@dataclass(frozen=True)
class Hit:
    index: int
    score: float


class BM25:
    def __init__(self, texts: list[str], k1: float, b: float) -> None:
        self.k1, self.b = k1, b
        self.counts = [Counter(tokenize(text)) for text in texts]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.mean_length = sum(self.lengths) / max(len(self.lengths), 1)
        frequency = Counter(term for counts in self.counts for term in counts)
        n = len(texts)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in frequency.items()}

    def search(self, question: str, k: int) -> list[Hit]:
        terms = set(tokenize(question))
        hits = []
        for index, (counts, length) in enumerate(zip(self.counts, self.lengths)):
            score = 0.0
            for term in terms & counts.keys():
                frequency = counts[term]
                norm = self.k1 * (1 - self.b + self.b * length / self.mean_length)
                score += self.idf[term] * frequency * (self.k1 + 1) / (frequency + norm)
            if score > 0:
                hits.append(Hit(index, score))
        return sorted(hits, key=lambda h: -h.score)[:k]
