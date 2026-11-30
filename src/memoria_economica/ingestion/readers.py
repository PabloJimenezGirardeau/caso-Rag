"""Lectura de documentos conservando la ubicación de cada bloque."""

import html
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Block:
    location: str
    text: str


def clean(text: str) -> str:
    """Une palabras cortadas por guion a final de línea y unifica espacios."""
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    return re.sub(r"\s+", " ", text).strip()


def read_pdf(path: Path) -> list[Block]:
    from pypdf import PdfReader

    blocks = []
    for number, page in enumerate(PdfReader(path).pages, 1):
        text = clean(page.extract_text() or "")
        if text:
            blocks.append(Block(f"página {number}", text))
    return blocks


def read_transcript(path: Path) -> list[Block]:
    """Párrafos de la transcripción de un discurso del Miller Center."""
    source = path.read_text(encoding="utf-8")
    start = source.find('<div class="transcript-inner">')
    if start < 0:
        raise ValueError(f"No se encuentra la transcripción en {path.name}.")
    body = source[start : source.find("</div>", start)]
    blocks = []
    for paragraph in re.findall(r"(?s)<p[^>]*>(.*?)</p>", body):
        text = clean(html.unescape(re.sub(r"<[^>]+>", " ", paragraph)))
        if text:
            blocks.append(Block(f"párrafo {len(blocks) + 1}", text))
    return blocks


def read_text(path: Path) -> list[Block]:
    paragraphs = re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig"))
    texts = [clean(p) for p in paragraphs]
    return [Block(f"párrafo {n}", t) for n, t in enumerate((t for t in texts if t), 1)]


READERS = {".pdf": read_pdf, ".html": read_transcript, ".txt": read_text}


def read_document(path: Path) -> list[Block]:
    try:
        reader = READERS[path.suffix.lower()]
    except KeyError:
        raise ValueError(f"Formato no admitido: {path.name}") from None
    return reader(path)
