"""Descarga las fuentes de config/downloads.toml y las registra en data/files.csv.

Uso: python scripts/download.py [FUENTE_ID ...]
Los archivos ya descargados no se vuelven a pedir: data/raw no se modifica.
"""

import csv
import hashlib
import io
import sys
import tomllib
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
FILES = ROOT / "data" / "files.csv"
FIELDS = ["fuente_id", "ruta", "url_descarga", "fecha_descarga", "bytes", "sha256"]
# Nombre genérico: no se envían datos personales a los servidores.
HEADERS = {"User-Agent": "python-urllib (academic use)"}


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=180) as response:
        return response.read()


def extract_member(content: bytes, prefix: str) -> bytes:
    """Devuelve el único fichero del zip cuyo nombre empieza por el prefijo."""
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        names = [n for n in archive.namelist() if n.startswith(prefix)]
        if len(names) != 1:
            raise ValueError(f"Se esperaba un fichero «{prefix}*» y hay {len(names)}.")
        return archive.read(names[0])


def read_records() -> dict[str, dict[str, str]]:
    if not FILES.exists():
        return {}
    with FILES.open(encoding="utf-8", newline="") as file:
        return {row["ruta"]: row for row in csv.DictReader(file, delimiter=";")}


def write_records(records: dict[str, dict[str, str]]) -> None:
    with FILES.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, FIELDS, delimiter=";", lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(records.values(), key=lambda r: (r["fuente_id"], r["ruta"])))


def save(records: dict[str, dict[str, str]], item: dict, path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    relative = path.relative_to(ROOT).as_posix()
    records[relative] = {
        "fuente_id": item["fuente_id"],
        "ruta": relative,
        "url_descarga": item["url"],
        "fecha_descarga": date.today().isoformat(),
        "bytes": str(len(content)),
        "sha256": hashlib.sha256(content).hexdigest(),
    }
    print(f"{item['fuente_id']}: {len(content):,} bytes en {relative}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    wanted = set(sys.argv[1:])
    config = tomllib.loads((ROOT / "config" / "downloads.toml").read_text(encoding="utf-8"))
    records = read_records()
    for item in config["descarga"]:
        if wanted and item["fuente_id"] not in wanted:
            continue
        # Un zip puede aportar varios ficheros; el resto de descargas, uno.
        targets = item.get("miembros") or {"": item["ruta"]}
        paths = {prefix: RAW / name for prefix, name in targets.items()}
        if all(p.exists() and p.relative_to(ROOT).as_posix() in records for p in paths.values()):
            print(f"{item['fuente_id']}: ya descargado {', '.join(targets.values())}")
            continue
        content = fetch(item["url"])
        for prefix, path in paths.items():
            save(records, item, path, extract_member(content, prefix) if prefix else content)
        write_records(records)


if __name__ == "__main__":
    main()
