"""Regenera la sección «Cifras» de docs/coverage.md a partir de la base de datos.

Uso: python scripts/coverage_map.py [--db RUTA]
Cada casilla lista las fuentes con datos en ese periodo, de mayor a menor prioridad.
"""

import sqlite3
import sys
from datetime import date
from pathlib import Path

from memoria_economica.config import ROOT, database_path, vocabulary

CONCEPTS = {
    "pib_nominal": "PIB nominal", "pib_real": "PIB real", "crecimiento_pib": "Crecimiento del PIB",
    "pib_por_habitante": "PIB por habitante", "inflacion": "Inflación", "desempleo": "Desempleo",
    "deuda_publica": "Deuda pública", "comercio_exterior": "Comercio exterior",
}
TERRITORIES = {
    "España": ["ESP"], "EE. UU.": ["USA"], "Alemania, Francia, Italia y Reino Unido": ["DEU", "FRA", "ITA", "GBR"],
    "Zona euro": ["EMU"], "Europa": ["EUROPA"], "América Latina": ["LCN"], "Asia": ["ASIA"], "Mundo": ["WLD"],
}
PERIODS = [(1900, 1913), (1914, 1945), (1946, 1959), (1960, 1979), (1980, 1999), (2000, 2024)]
# No es deuda bruta de las administraciones: no cuenta para «Deuda pública».
EXCLUDED = {"fred_deuda_publico"}


def years_by_source(db, concept: str, territory_ids: list[str]) -> dict[str, set[int]]:
    rows = db.execute(
        f"""SELECT o.source_id, o.year, MIN(i.priority) AS priority FROM observations o JOIN indicators i USING (indicator_id)
            WHERE i.concept = ? AND o.territory_id IN ({",".join("?" * len(territory_ids))})
            AND o.indicator_id NOT IN ({",".join("?" * len(EXCLUDED))})
            GROUP BY o.source_id, o.year""",
        (concept, *territory_ids, *EXCLUDED),
    ).fetchall()
    found: dict[str, set[int]] = {}
    for source, year, _ in rows:
        found.setdefault(source, set()).add(year)
    return found


def cell(db, concept: str, countries: list[str], period: tuple[int, int]) -> str:
    """Una fuente está completa si cubre todos los años del periodo en todos los países del grupo."""
    want = set(range(period[0], period[1] + 1))
    names = vocabulary()["territorios"]
    per_country = [years_by_source(db, concept, names[c].get("ids", [c])) for c in countries]
    sources = sorted({s for found in per_country for s in found}, key=lambda s: (s[0], int(s[1:])))
    parts = []
    for source in sources:
        covered = [found.get(source, set()) & want for found in per_country]
        if not any(covered):
            continue
        parts.append(source + ("" if all(c == want for c in covered) else "*"))
    return ", ".join(parts) or "hueco"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    path = Path(sys.argv[sys.argv.index("--db") + 1]) if "--db" in sys.argv else database_path()
    if not path.exists():
        raise SystemExit(f"No existe {path}. Ejecuta antes scripts/build.py.")
    db = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)  # solo lectura: nunca crea un archivo
    lines = [
        "## Cifras", "",
        f"Generado por `scripts/coverage_map.py` a partir de la base de datos el {date.today().isoformat()}. "
        "Cada casilla lista las fuentes con datos en ese periodo. Los territorios y los cortes temporales los hemos "
        "elegido a partir de las preguntas y episodios del enunciado.", "",
        "- `*` faltan años del periodo o algún país del grupo.",
        "- `hueco`: ninguna fuente de la base tiene datos; el sistema debe abstenerse.",
        "- Europa, Asia y Mundo de la ONU siguen la clasificación M49; Zona euro reúne el agregado del Banco Mundial y los de Eurostat, que declaran su composición.",
        "- La deuda federal de FRED no se cuenta: no es la deuda bruta de las administraciones.",
        "- El periodo `2000–hoy` se considera completo si llega a 2024.",
    ]
    gaps = total = 0
    for concept, title in CONCEPTS.items():
        lines += ["", f"### {title}", "", "| Territorio | " + " | ".join(f"{a}–{b if b < 2024 else 'hoy'}" for a, b in PERIODS) + " |",
                  "|" + "---|" * (len(PERIODS) + 1)]
        for name, countries in TERRITORIES.items():
            cells = [cell(db, concept, countries, p) for p in PERIODS]
            gaps += cells.count("hueco")
            total += len(cells)
            lines.append(f"| {name} | " + " | ".join(cells) + " |")
    target = ROOT / "docs" / "coverage.md"
    text = target.read_text(encoding="utf-8")
    target.write_text(text.split("## Cifras")[0] + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"Mapa de cifras: {total} casillas, {gaps} huecos")


if __name__ == "__main__":
    main()
