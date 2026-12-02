"""Registra en data/files.csv los documentos bajados a mano.

Uso: python scripts/register_manual.py [--carpeta series/fmi] FUENTE_ID=archivo [FUENTE_ID=archivo ...]
El archivo, que debe estar en data/raw/<carpeta> (por defecto, documentos), se renombra a
«<fuente>_manual.<ext>» y se anotan su huella y su fecha. Comprueba que un PDF lo sea de verdad.
Si el archivo está en otro sitio, se puede dar su ruta completa: se mueve a la carpeta.
"""

import csv
import hashlib
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "data" / "raw" / "documentos"
FILES = ROOT / "data" / "files.csv"
INVENTORY = ROOT / "data" / "inventory.csv"
LINKS = ROOT / "docs" / "manual_downloads.md"


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


def write(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, list(rows[0]), delimiter=";", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def manual_links() -> dict[str, str]:
    """El enlace de cada fuente en docs/manual_downloads.md, que es el que se usó."""
    links = {}
    for line in LINKS.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 4 and cells[0].startswith(("D", "S")):
            links[cells[0]] = cells[3].strip("<>")
    return links


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    folder = FOLDER
    if "--carpeta" in args:
        i = args.index("--carpeta")
        folder = ROOT / "data" / "raw" / args[i + 1]
        del args[i : i + 2]
    folder.mkdir(parents=True, exist_ok=True)
    pairs = [arg.split("=", 1) for arg in args]
    files, inventory, links = read(FILES), read(INVENTORY), manual_links()
    known = {row["fuente_id"] for row in inventory}
    for source, name in pairs:
        if source not in known:
            raise SystemExit(f"{source} no está en el inventario.")
        path = Path(name) if Path(name).is_absolute() else folder / name
        target = folder / f"{source.lower()}_manual{path.suffix.lower()}"
        content = path.read_bytes()
        if target.suffix == ".pdf" and not content.startswith(b"%PDF-"):
            raise SystemExit(f"{name} no es un PDF.")
        if target.exists() and target != path:
            raise SystemExit(f"Ya existe {target.name}.")
        downloaded = date.fromtimestamp(path.stat().st_mtime).isoformat()
        path.rename(target)
        relative = target.relative_to(ROOT).as_posix()
        files = [row for row in files if row["ruta"] != relative]
        files.append({
            "fuente_id": source, "ruta": relative, "url_descarga": links.get(source, ""),
            "fecha_descarga": downloaded, "bytes": str(len(content)),
            "sha256": hashlib.sha256(content).hexdigest(),
        })
        for row in inventory:
            if row["fuente_id"] == source:
                row["estado"] = "descargada a mano"
                row["cobertura_comprobada"] = "texto extraíble comprobado; asignación al mapa pendiente de leer"
        print(f"{source}: {name} → {target.name} ({len(content):,} bytes, {downloaded})")
    write(FILES, sorted(files, key=lambda r: (r["fuente_id"], r["ruta"])))
    write(INVENTORY, inventory)


if __name__ == "__main__":
    main()
