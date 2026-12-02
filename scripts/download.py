"""Descarga las fuentes de config/downloads.toml y las registra en data/files.csv.

Uso: python scripts/download.py [FUENTE_ID ...]
Los archivos ya descargados no se vuelven a pedir: data/raw no se modifica.
"""

import csv
import hashlib
import io
import sys
import time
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
PAUSE_SECONDS = 1.5  # entre peticiones, por cortesía con los servidores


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
    relative = path.relative_to(ROOT).as_posix()
    digest = hashlib.sha256(content).hexdigest()
    # Si ya estaba anotado, tiene que ser exactamente el mismo archivo.
    if relative in records and records[relative]["sha256"] != digest:
        raise ValueError(f"{relative} ha cambiado en la fuente desde {records[relative]['fecha_descarga']}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    if relative in records:
        print(f"{item['fuente_id']}: {relative} coincide con la huella anotada")
        return
    records[relative] = {
        "fuente_id": item["fuente_id"],
        "ruta": relative,
        "url_descarga": item["url"],
        "fecha_descarga": date.today().isoformat(),
        "bytes": str(len(content)),
        "sha256": digest,
    }
    print(f"{item['fuente_id']}: {len(content):,} bytes en {relative}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    wanted = set(sys.argv[1:])
    config = tomllib.loads((ROOT / "config" / "downloads.toml").read_text(encoding="utf-8"))
    records = read_records()
    failures = []
    for item in config["descarga"]:
        if wanted and item["fuente_id"] not in wanted:
            continue
        # Un zip puede aportar varios ficheros; el resto de descargas, uno.
        targets = item.get("miembros") or {"": item["ruta"]}
        paths = {prefix: RAW / name for prefix, name in targets.items()}
        if all(p.exists() and p.relative_to(ROOT).as_posix() in records for p in paths.values()):
            print(f"{item['fuente_id']}: ya descargado {', '.join(targets.values())}")
            continue
        try:
            content = fetch(item["url"])
            for prefix, path in paths.items():
                part = extract_member(content, prefix) if prefix else content
                # Algunas webs devuelven una página de aviso en lugar del documento.
                if path.suffix == ".pdf" and not part.startswith(b"%PDF-"):
                    raise ValueError("la respuesta no es un PDF")
                save(records, item, path, part)
        except (OSError, ValueError) as error:
            failures.append(f"{item['fuente_id']}: {error}")
        write_records(records)
        time.sleep(PAUSE_SECONDS)
    if failures:
        print("\nNo descargados:\n" + "\n".join(failures))
        sys.exit(1)


if __name__ == "__main__":
    main()
