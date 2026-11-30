import sqlite3
import zlib
from pathlib import Path

import numpy as np
import pytest

from memoria_economica.config import settings
from memoria_economica.database import create, open_read_only
from memoria_economica.engine import Engine
from memoria_economica.retrieval import embeddings
from memoria_economica.text import tokenize


def fake_embed(texts: list[str], batch: int = 32) -> np.ndarray:
    """Vectores por palabras: los tests no necesitan descargar el modelo."""
    vectors = np.zeros((len(texts), 1024), dtype=np.float32)
    for row, text in enumerate(texts):
        for token in tokenize(text):
            vectors[row, zlib.crc32(token.encode()) % 1024] += 1
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.where(norms == 0, 1, norms)


@pytest.fixture
def db(tmp_path: Path) -> sqlite3.Connection:
    """Base mínima con datos inventados: no depende de data/raw."""
    path = tmp_path / "test.db"
    connection = create(path)
    with connection:
        connection.execute("INSERT INTO sources VALUES ('S01', 'Serie de prueba', 'Institución', 'http://x')")
        connection.execute("INSERT INTO sources VALUES ('D01', 'Documento de prueba', 'Autor', 'http://y')")
        connection.execute("INSERT INTO files VALUES ('s.csv', 'S01', '2026-01-01', 'a')")
        connection.execute("INSERT INTO files VALUES ('d.pdf', 'D01', '2026-01-01', 'b')")
        connection.execute("INSERT INTO indicators VALUES ('bm_desempleo', 'desempleo', 'Desempleo', 'x', '%', 'tasa', NULL, 1)")
        connection.execute("INSERT INTO indicators VALUES ('m_pib', 'pib_por_habitante', 'PIB pc', 'y', 'dólares', 'nivel', 2011, 1)")
        connection.execute("INSERT INTO territories VALUES ('ESP', 'España', 'pais')")
        connection.execute("INSERT INTO indicators VALUES ('oit_desempleo', 'desempleo', 'Desempleo OIT', 'z', '%', 'tasa', NULL, 2)")
        rows = [("bm_desempleo", 2008, 10.0), ("bm_desempleo", 2009, 18.0), ("oit_desempleo", 2009, 18.5),
                ("m_pib", 2008, 100.0), ("m_pib", 2009, 95.0)]
        for indicator, year, value in rows:
            connection.execute(
                "INSERT INTO observations (indicator_id, source_id, territory_id, year, value, path, location)"
                " VALUES (?, 'S01', 'ESP', ?, ?, 's.csv', 'fila 1')",
                (indicator, year, value),
            )
        connection.execute("INSERT INTO exclusions VALUES ('m_pib', 'ESP', 2010, 's.csv', 'fila 1', 'cero imposible')")
        for page, text in enumerate(
            ("El Plan de Estabilización de 1959 abrió la economía española.", "La cosecha de trigo fue abundante."), 1
        ):
            connection.execute(
                "INSERT INTO chunks (source_id, path, location, text) VALUES ('D01', 'd.pdf', ?, ?)",
                (f"página {page}", text),
            )
            vector = fake_embed([text])[0].tobytes()
            connection.execute("INSERT INTO embeddings VALUES (?, ?)", (page, vector))
        for key in ("modelo", "revision"):
            connection.execute("INSERT INTO metadata VALUES (?, ?)", (key, settings()["embeddings"][key]))
    connection.close()
    return open_read_only(path)


@pytest.fixture
def engine(db: sqlite3.Connection, monkeypatch: pytest.MonkeyPatch) -> Engine:
    monkeypatch.setattr(embeddings, "embed", fake_embed)
    return Engine(db)
