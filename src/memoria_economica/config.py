"""Configuración y rutas del proyecto."""

import tomllib
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INSUFFICIENT_EVIDENCE = "No dispongo de evidencia suficiente para responder"


def _load(name: str) -> dict:
    return tomllib.loads((ROOT / "config" / name).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def settings() -> dict:
    return _load("settings.toml")


@lru_cache(maxsize=1)
def vocabulary() -> dict:
    return _load("vocabulary.toml")


@lru_cache(maxsize=1)
def series_config() -> list[dict]:
    return _load("series.toml")["serie"]


@lru_cache(maxsize=1)
def page_ranges() -> dict[str, set[int]]:
    """Páginas que se indexan de cada documento recortado (config/corpus.toml)."""
    ranges = {}
    for cut in _load("corpus.toml")["recorte"]:
        pages = set()
        for part in cut["paginas"].split(","):
            start, _, end = part.strip().partition("-")
            pages.update(range(int(start), int(end or start) + 1))
        ranges[cut["fuente_id"]] = pages
    return ranges


def database_path() -> Path:
    return ROOT / settings()["rutas"]["base_datos"]


def model_cache() -> Path:
    """Los modelos se guardan dentro del entorno virtual del proyecto."""
    return ROOT / ".venv" / "models"


def model_path() -> Path:
    return model_cache() / settings()["embeddings"]["modelo"].replace("/", "--")
