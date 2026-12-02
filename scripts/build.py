"""Construye la base de datos a partir de data/raw.

Uso: python scripts/build.py [--permitir-faltantes]
Con --permitir-faltantes, los archivos que no estén en data/raw se omiten con un aviso,
en lugar de detener la construcción. Sirve para otro equipo que no tenga todas las descargas.
"""

import csv
import hashlib
import sys
import time

from memoria_economica.config import ROOT, database_path, page_ranges, series_config, settings, vocabulary
from memoria_economica.database import create
from memoria_economica.ingestion.chunking import split
from memoria_economica.ingestion.readers import read_document
from memoria_economica.retrieval.embeddings import count_tokens, device, embed
from memoria_economica.text import normalize
from memoria_economica.series.loaders import GROUP_IDS, READERS, read_world_bank_kinds, un_codes

TERRITORIES = "data/raw/series/bm/paises.csv"


def read_table(name: str) -> list[dict[str, str]]:
    with (ROOT / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


def load_files(db, allow_missing: bool) -> list[dict[str, str]]:
    """Registra fuentes y archivos tras comprobar que cada archivo es el que se descargó."""
    inventory = {row["fuente_id"]: row for row in read_table("data/inventory.csv")}
    records = []
    for record in read_table("data/files.csv"):
        # Los documentos descartados por calidad no entran en el índice.
        if "no utilizable" in inventory[record["fuente_id"]]["estado"]:
            continue
        path = ROOT / record["ruta"]
        if not path.exists():
            if not allow_missing:
                raise FileNotFoundError(f"Falta {record['ruta']}. Usa --permitir-faltantes para omitirlo.")
            print(f"Aviso: falta {record['ruta']}; se omite")
            continue
        records.append(record)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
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
    return records


def load_series(db, serie: dict, kinds: dict[str, str]) -> None:
    db.execute(
        "INSERT INTO indicators VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (serie["id"], serie["concepto"], serie["nombre"], serie["original"], serie["unidad"],
         serie["tipo"], serie.get("anio_base"), serie["prioridad"]),
    )
    names = vocabulary()["territorios"]
    loaded = excluded = 0
    for o in READERS[serie["lector"]](ROOT / serie["ruta"], serie["original"]):
        # Nombre en español si se conoce; si no, el de la fuente.
        name = names.get(o.territory_id, {}).get("nombre", o.territory)
        db.execute(
            "INSERT OR IGNORE INTO territories VALUES (?, ?, ?)",
            (o.territory_id, name, kinds.get(o.territory_id, "pais")),
        )
        if o.value == 0 and serie.get("cero") == "imposible":
            db.execute(
                "INSERT INTO exclusions VALUES (?, ?, ?, ?, ?, ?)",
                (serie["id"], o.territory_id, o.year, serie["ruta"], o.location, "cero imposible: dato ausente"),
            )
            excluded += 1
            continue
        db.execute(
            """INSERT INTO observations
               (indicator_id, source_id, territory_id, year, value, path, location, method)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (serie["id"], serie["fuente"], o.territory_id, o.year, o.value, serie["ruta"], o.location, o.method),
        )
        loaded += 1
    note = f", {excluded} excluidas" if excluded else ""
    print(f"{serie['fuente']} {serie['id']}: {loaded:,} observaciones{note}")


def page_number(location: str) -> int | None:
    return int(location.split()[1]) if location.startswith("página ") else None


def load_document(db, record: dict[str, str]) -> None:
    options = settings()["chunks"]
    pages = page_ranges().get(record["fuente_id"])
    seen: set[str] = set()
    count = repeated = 0
    for block in read_document(ROOT / record["ruta"]):
        # Los documentos largos solo aportan sus capítulos útiles (config/corpus.toml).
        if pages is not None and page_number(block.location) not in pages:
            continue
        for chunk in split(block, options["palabras"], options["solapamiento"]):
            # Un trozo idéntico a otro del mismo documento no aporta nada y desplazaría a otros.
            key = normalize(chunk.text)
            if key in seen:
                repeated += 1
                continue
            seen.add(key)
            db.execute(
                "INSERT INTO chunks (source_id, path, location, text) VALUES (?, ?, ?, ?)",
                (record["fuente_id"], record["ruta"], chunk.location, chunk.text),
            )
            count += 1
    notes = [f"{repeated} repetidos omitidos"] if repeated else []
    if pages is not None:
        notes.append(f"recortado a {len(pages)} páginas")
    print(f"{record['fuente_id']}: {count:,} trozos" + (f" ({', '.join(notes)})" if notes else ""))


def load_embeddings(db) -> None:
    """Los vectores se guardan: no se recalculan en cada pregunta."""
    rows = db.execute("SELECT chunk_id, text FROM chunks ORDER BY chunk_id").fetchall()
    options = settings()["embeddings"]
    start = time.perf_counter()
    vectors = embed([text for _, text in rows])
    seconds = time.perf_counter() - start
    db.executemany(
        "INSERT INTO embeddings VALUES (?, ?)", [(i, v.tobytes()) for (i, _), v in zip(rows, vectors)]
    )
    for key in ("modelo", "revision"):
        db.execute("INSERT INTO metadata VALUES (?, ?)", (key, options[key]))
    cut = sum(count_tokens(text) > options["max_tokens"] for _, text in rows)
    print(f"Embeddings: {len(rows)} trozos en {seconds:.0f} s con {device()}, {vectors.shape[1]} dimensiones, {cut} recortados por el modelo")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    db = create(database_path())
    with db:
        records = load_files(db, "--permitir-faltantes" in sys.argv)
        kinds = read_world_bank_kinds(ROOT / TERRITORIES)
        kinds |= {code: "agregado" for code in GROUP_IDS}
        kinds |= {c["id"]: "agregado" if c["agregado"] else "pais" for c in un_codes().values()}
        present = {record["ruta"] for record in records}
        for serie in series_config():
            if serie["ruta"] in present:
                load_series(db, serie, kinds)
        for record in records:
            if record["ruta"].startswith("data/raw/documentos/"):
                load_document(db, record)
        load_embeddings(db)
    db.close()


if __name__ == "__main__":
    main()
