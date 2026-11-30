"""Construye la base de datos a partir de data/raw. Uso: python scripts/build.py"""

import csv
import hashlib
import sys

from memoria_economica.config import ROOT, database_path, settings, vocabulary
from memoria_economica.database import create
from memoria_economica.ingestion.chunking import split
from memoria_economica.ingestion.readers import read_document
from memoria_economica.retrieval.embeddings import count_tokens, embed
from memoria_economica.series.loaders import GDP_PER_CAPITA, UNEMPLOYMENT, read_maddison, read_world_bank

# Cómo se lee cada serie. Los documentos se leen según su extensión.
SERIES = {
    "data/raw/series/bm_paro_nacional_esp.csv": (UNEMPLOYMENT, read_world_bank),
    "data/raw/series/maddison_2023.xlsx": (GDP_PER_CAPITA, read_maddison),
}


def read_table(name: str) -> list[dict[str, str]]:
    with (ROOT / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


def load_series(db, record: dict[str, str]) -> int:
    indicator, reader = SERIES[record["ruta"]]
    db.execute(
        "INSERT OR IGNORE INTO indicators VALUES (?, ?, ?, ?, ?)",
        (indicator.indicator_id, indicator.name, indicator.unit, indicator.kind, indicator.base_year),
    )
    count = 0
    for o in reader(ROOT / record["ruta"]):
        # Nombre en español si se conoce; si no, el de la fuente.
        name = vocabulary()["territorios"].get(o.territory_id, {}).get("nombre", o.territory)
        db.execute("INSERT OR IGNORE INTO territories VALUES (?, ?)", (o.territory_id, name))
        db.execute(
            """INSERT INTO observations
               (indicator_id, source_id, territory_id, year, value, path, location)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (indicator.indicator_id, record["fuente_id"], o.territory_id, o.year, o.value,
             record["ruta"], o.location),
        )
        count += 1
    return count


def load_document(db, record: dict[str, str]) -> int:
    options = settings()["chunks"]
    count = 0
    for block in read_document(ROOT / record["ruta"]):
        for chunk in split(block, options["palabras"], options["solapamiento"]):
            db.execute(
                "INSERT INTO chunks (source_id, path, location, text) VALUES (?, ?, ?, ?)",
                (record["fuente_id"], record["ruta"], chunk.location, chunk.text),
            )
            count += 1
    return count


def load_embeddings(db) -> None:
    """Los vectores se guardan: no se recalculan en cada pregunta."""
    rows = db.execute("SELECT chunk_id, text FROM chunks ORDER BY chunk_id").fetchall()
    options = settings()["embeddings"]
    vectors = embed([text for _, text in rows])
    db.executemany(
        "INSERT INTO embeddings VALUES (?, ?)", [(i, v.tobytes()) for (i, _), v in zip(rows, vectors)]
    )
    for key in ("modelo", "revision"):
        db.execute("INSERT INTO metadata VALUES (?, ?)", (key, options[key]))
    cut = sum(count_tokens(text) > options["max_tokens"] for _, text in rows)
    print(f"Embeddings: {len(rows)} trozos, {vectors.shape[1]} dimensiones, {cut} recortados por el modelo")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    inventory = {row["fuente_id"]: row for row in read_table("data/inventory.csv")}
    db = create(database_path())
    with db:
        for record in read_table("data/files.csv"):
            # Si el archivo no es el que se descargó, se detiene: la procedencia dejaría de ser cierta.
            digest = hashlib.sha256((ROOT / record["ruta"]).read_bytes()).hexdigest()
            if digest != record["sha256"]:
                raise ValueError(f"La huella de {record['ruta']} no coincide con data/files.csv.")
            source = inventory[record["fuente_id"]]
            db.execute(
                "INSERT OR IGNORE INTO sources VALUES (?, ?, ?, ?)",
                (record["fuente_id"], source["titulo"], source["autor_institucion"], source["url"]),
            )
            db.execute(
                "INSERT INTO files VALUES (?, ?, ?, ?)",
                (record["ruta"], record["fuente_id"], record["fecha_descarga"], record["sha256"]),
            )
            if record["ruta"] in SERIES:
                print(f"{record['fuente_id']}: {load_series(db, record):,} observaciones")
            else:
                print(f"{record['fuente_id']}: {load_document(db, record):,} trozos")
        load_embeddings(db)
    db.close()


if __name__ == "__main__":
    main()
