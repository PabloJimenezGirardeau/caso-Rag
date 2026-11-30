"""Clasificación de la pregunta por reglas: histórica, numérica o mixta."""

import re
from dataclasses import dataclass

from memoria_economica.config import vocabulary
from memoria_economica.text import normalize

MIN_YEAR, MAX_YEAR = 1900, 2100
CAUSAL = re.compile(
    r"\b(por que|causas?|factores|consecuencias?|explica|politicas?|medidas|relacion|diferencias?|afecto|papel)\b"
)
RANGES = (
    r"entre (\d{4}) y (?:el )?(\d{4})",
    r"(?:de|desde) (\d{4}) (?:a|hasta) (\d{4})",
    r"(\d{4})\s*[-–]\s*(\d{4})",
)


@dataclass(frozen=True)
class Query:
    kind: str  # "historica", "numerica" o "mixta"
    indicators: list[dict]
    territories: list[str]
    years: list[int]


def _pattern(term: str) -> str:
    return rf"(?<!\w){re.escape(term)}(?!\w)"


DECADES = {
    "veinte": 1920, "treinta": 1930, "cuarenta": 1940, "cincuenta": 1950,
    "sesenta": 1960, "setenta": 1970, "ochenta": 1980, "noventa": 1990,
}


def find_years(text: str) -> list[int]:
    """Rangos («entre 2008 y 2015», «2008-2015»), décadas y años sueltos."""
    years: set[int] = set()
    for name in re.findall(r"anos (\w+)", text):
        if name in DECADES:
            years.update(range(DECADES[name], DECADES[name] + 10))
    for pattern in RANGES:
        for start, end in re.findall(pattern, text):
            if int(start) <= int(end):
                years.update(range(int(start), int(end) + 1))
    years.update(int(y) for y in re.findall(r"(?<!\d)(\d{4})(?!\d)", text))
    return sorted(y for y in years if MIN_YEAR <= y <= MAX_YEAR)


def classify(question: str) -> Query:
    text = normalize(question)
    # «Guerra Mundial» no es una pregunta sobre el mundo.
    places = text.replace("guerra mundial", "guerra")
    indicators: list[dict] = []
    rest = text
    # Los términos más largos primero: «pib real por habitante» antes que «pib real».
    terms = [(t, item) for item in vocabulary()["indicador"] for t in item["terminos"]]
    for term, item in sorted(terms, key=lambda pair: -len(pair[0])):
        if re.search(_pattern(term), rest):
            rest = re.sub(_pattern(term), " ", rest)
            if item not in indicators:
                indicators.append(item)
    territories = [
        code
        for code, item in vocabulary()["territorios"].items()
        if any(re.search(_pattern(name), places) for name in item["terminos"])
    ]
    years = find_years(text)
    if not indicators:
        kind = "historica"
    elif CAUSAL.search(text) or not (territories and years):
        kind = "mixta"
    else:
        kind = "numerica"
    return Query(kind, indicators, territories, years)
