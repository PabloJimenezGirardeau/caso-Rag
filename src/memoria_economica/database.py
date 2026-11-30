"""Base de datos SQLite: fuentes, series y trozos con su procedencia."""

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE sources (
    source_id TEXT PRIMARY KEY, title TEXT NOT NULL, institution TEXT NOT NULL, url TEXT NOT NULL
);
CREATE TABLE files (
    path TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources,
    downloaded_on TEXT NOT NULL, sha256 TEXT NOT NULL
);
CREATE TABLE indicators (
    indicator_id TEXT PRIMARY KEY, name TEXT NOT NULL, unit TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('tasa', 'nivel')), base_year INTEGER
);
CREATE TABLE territories (territory_id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE observations (
    observation_id INTEGER PRIMARY KEY,
    indicator_id TEXT NOT NULL REFERENCES indicators,
    source_id TEXT NOT NULL REFERENCES sources,
    territory_id TEXT NOT NULL REFERENCES territories,
    year INTEGER NOT NULL, value REAL NOT NULL,
    path TEXT NOT NULL REFERENCES files, location TEXT NOT NULL,
    UNIQUE (indicator_id, source_id, territory_id, year)
);
CREATE TABLE chunks (
    chunk_id INTEGER PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources,
    path TEXT NOT NULL REFERENCES files, location TEXT NOT NULL, text TEXT NOT NULL
);
CREATE TABLE embeddings (chunk_id INTEGER PRIMARY KEY REFERENCES chunks, vector BLOB NOT NULL);
CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""


def create(path: Path) -> sqlite3.Connection:
    """Crea la base desde cero: siempre se puede reconstruir a partir de data/raw."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    return connection


def open_read_only(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"No existe {path.name}. Ejecuta antes scripts/build.py.")
    connection = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    return connection
