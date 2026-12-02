"""Control de calidad de los documentos descargados. Uso: python scripts/check_corpus.py

Escribe evaluation/corpus_check.csv: páginas, palabras, páginas sin texto, idioma y avisos.
"""

import csv
import re
import statistics
import sys

from memoria_economica.config import ROOT
from memoria_economica.ingestion.readers import read_document

ES = set(
    """de la que el en y a los del se las por un para con no una su al lo como más o pero sus le ya este sí porque
    esta entre cuando muy sin sobre también hasta hay donde desde todo durante todos uno les ni contra otros ese eso""".split()
)
EN = set(
    """the of and to in a is that for it as was with be by on not he his but at are this have from or had an they which
    one were all there would their we been has when who will more no if out so its about into than them can other new""".split()
)
MIN_CHARS_PER_PAGE = 200
MIN_COMMON = 0.2  # proporción mínima de palabras muy comunes en una página legible
FIELDS = ["fuente_id", "titulo", "bloques", "palabras", "sin_texto", "idioma", "legibilidad", "paginas_dudosas", "avisos"]


def language(words: list[str]) -> str:
    spanish, english = sum(w in ES for w in words), sum(w in EN for w in words)
    return "es" if spanish > english else "en"


def readability(texts: list[str]) -> list[float]:
    """Proporción de palabras muy comunes en cada bloque con texto suficiente."""
    values = []
    for text in texts:
        words = re.findall(r"[^\W\d_]+", text.lower())
        if len(words) >= 40:
            values.append(max(sum(w in ES for w in words), sum(w in EN for w in words)) / len(words))
    return values


def pages_without_text(path) -> int:
    if path.suffix != ".pdf":
        return 0
    from pypdf import PdfReader

    return sum(len((p.extract_text() or "").strip()) < MIN_CHARS_PER_PAGE for p in PdfReader(path).pages)


def check(record: dict, source: dict) -> dict:
    path = ROOT / record["ruta"]
    blocks = read_document(path)
    text = " ".join(b.text for b in blocks)
    words = re.findall(r"[^\W\d_]+", text.lower())
    empty = pages_without_text(path)
    quality = readability([b.text for b in blocks])
    median = statistics.median(quality) if quality else 0.0
    doubtful = sum(value < MIN_COMMON for value in quality)
    found = language(words)
    warnings = []
    if not words:
        warnings.append("sin texto")
    elif empty > 0.2 * max(len(blocks), 1):
        warnings.append("muchas páginas sin texto")
    if quality and median < MIN_COMMON:
        warnings.append("texto ilegible")
    elif quality and doubtful > 0.15 * len(quality):
        warnings.append("varias páginas dudosas (tablas o mala extracción)")
    if words and found != source["idioma"]:
        warnings.append(f"idioma distinto del anotado ({source['idioma']})")
    return {
        "fuente_id": record["fuente_id"], "titulo": source["titulo"][:60], "bloques": len(blocks),
        "palabras": len(text.split()), "sin_texto": empty, "idioma": found,
        "legibilidad": f"{median:.2f}", "paginas_dudosas": doubtful, "avisos": " · ".join(warnings),
    }


def read_table(name: str) -> list[dict[str, str]]:
    with (ROOT / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    inventory = {row["fuente_id"]: row for row in read_table("data/inventory.csv")}
    records = [r for r in read_table("data/files.csv") if r["ruta"].startswith("data/raw/documentos/")]
    results = [check(r, inventory[r["fuente_id"]]) for r in sorted(records, key=lambda r: r["fuente_id"])]
    with (ROOT / "evaluation" / "corpus_check.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, FIELDS, delimiter=";", lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    for r in results:
        print(f"{r['fuente_id']} {r['bloques']:>4} bloques {r['palabras']:>7,} palabras {r['idioma']} sin_texto {r['sin_texto']:>3}  {r['avisos']}")
    total = sum(r["palabras"] for r in results)
    print(f"{len(results)} documentos, {total:,} palabras")


if __name__ == "__main__":
    main()
