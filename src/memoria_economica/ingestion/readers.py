"""Lectura de documentos conservando la ubicación de cada bloque."""

import logging
import re
from dataclasses import dataclass
from html.parser import HTMLParser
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

    # pypdf avisa en cada página de algunas tipografías; el texto se extrae igual
    # (lo mide scripts/check_corpus.py). Solo se muestran los errores.
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    blocks = []
    for number, page in enumerate(PdfReader(path).pages, 1):
        text = clean(page.extract_text() or "")
        if text:
            blocks.append(Block(f"página {number}", text))
    return blocks


class _Paragraphs(HTMLParser):
    """Párrafos de una página, sin menús, formularios ni pies."""

    SKIP = {"script", "style", "nav", "header", "footer", "aside", "form", "noscript", "button", "svg", "select"}
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "blockquote", "div", "td", "br", "section", "article", "hr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.parts: list[str] = []
        self.paragraphs: list[str] = []

    def flush(self) -> None:
        text = clean(" ".join(self.parts))
        self.parts = []
        if text:
            self.paragraphs.append(text)

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.depth += 1
        elif tag in self.BLOCK:
            self.flush()

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.depth = max(0, self.depth - 1)
        elif tag in self.BLOCK:
            self.flush()

    def handle_data(self, data):
        if self.depth == 0:
            self.parts.append(data)


# Dónde empieza y acaba el texto en cada web. Lo demás son menús y avisos.
HTML_LIMITS = (
    ("millercenter.org", '<div class="transcript-inner">', "</div>"),
)
MIN_WORDS = 8  # los bloques más cortos son enlaces, rótulos o restos de menú


def read_html(path: Path) -> list[Block]:
    source = path.read_text(encoding="utf-8", errors="replace")
    for site, start, end in HTML_LIMITS:
        if site in source and start in source:
            begin = source.find(start)
            source = source[begin : source.find(end, begin)]
            break
    else:
        main = re.search(r"(?is)<main\b.*?</main>", source)
        source = main.group(0) if main else source
    parser = _Paragraphs()
    parser.feed(source)
    parser.flush()
    texts = [t for t in parser.paragraphs if len(t.split()) >= MIN_WORDS]
    return [Block(f"párrafo {n}", t) for n, t in enumerate(texts, 1)]


def read_text(path: Path) -> list[Block]:
    paragraphs = re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig"))
    texts = [clean(p) for p in paragraphs]
    return [Block(f"párrafo {n}", t) for n, t in enumerate((t for t in texts if t), 1)]


READERS = {".pdf": read_pdf, ".html": read_html, ".txt": read_text}


def read_document(path: Path) -> list[Block]:
    try:
        reader = READERS[path.suffix.lower()]
    except KeyError:
        raise ValueError(f"Formato no admitido: {path.name}") from None
    return reader(path)
