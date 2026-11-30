"""Normalización de texto compartida por la búsqueda y el clasificador."""

import re
import unicodedata

STOPWORDS = set(
    """a al ante aquel aquella como con cual cuales cuando cuanto cuanta cuantos cuantas de del desde donde
    durante e el ella en entre era es esa ese esta este fue fueron ha hacia hasta hay la las lo los mas me mi
    muy no o para pero por porque que quien se segun ser si sin sobre son su sus tan te tuvo u un una uno unos
    unas y ya the of and to in on for with by at from is was were an as that this it its be or are""".split()
)


def normalize(text: str) -> str:
    """Minúsculas y sin tildes; los espacios quedan unificados."""
    decomposed = unicodedata.normalize("NFD", text.casefold())
    plain = "".join(c for c in decomposed if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", plain).strip()


def tokenize(text: str) -> list[str]:
    """Términos con significado, con un plural muy simple reducido."""
    tokens = []
    for token in re.findall(r"\w+", normalize(text)):
        if token in STOPWORDS or (len(token) < 2 and not token.isdigit()):
            continue
        if len(token) > 4 and token.endswith("s"):
            token = token[:-1]
        tokens.append(token)
    return tokens
