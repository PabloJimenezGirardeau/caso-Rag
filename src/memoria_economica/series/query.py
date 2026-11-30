"""Consulta exacta de series. Sin embeddings ni LLM."""

import sqlite3
from dataclasses import dataclass, field


@dataclass
class SeriesResult:
    indicator: str
    unit: str
    kind: str
    base_year: int | None
    territory: str
    source_id: str
    source: str
    institution: str
    path: str
    points: list[tuple[int, float, str]] = field(default_factory=list)
    missing: list[int] = field(default_factory=list)
    coverage: tuple[int, int] = (0, 0)

    def change(self) -> tuple[float, str] | None:
        """Variación entre el primer y el último año: puntos en tasas, porcentaje en niveles."""
        if len(self.points) < 2:
            return None
        first, last = self.points[0][1], self.points[-1][1]
        if self.kind == "tasa":
            return last - first, "puntos porcentuales"
        if first == 0:
            return None
        return 100 * (last / first - 1), "%"


def query(
    db: sqlite3.Connection, indicator_id: str, territory_id: str, years: list[int]
) -> list[SeriesResult]:
    """Un resultado por fuente: si dos discrepan, se devuelven ambas."""
    rows = db.execute(
        """SELECT i.name, i.unit, i.kind, i.base_year, t.name AS territory, s.source_id,
                  s.title, s.institution, o.path, o.year, o.value, o.location
           FROM observations o JOIN indicators i USING (indicator_id)
           JOIN territories t USING (territory_id) JOIN sources s USING (source_id)
           WHERE o.indicator_id = ? AND o.territory_id = ? ORDER BY s.source_id, o.year""",
        (indicator_id, territory_id),
    ).fetchall()
    results: dict[str, SeriesResult] = {}
    for row in rows:
        if row["source_id"] not in results:
            results[row["source_id"]] = SeriesResult(
                row["name"], row["unit"], row["kind"], row["base_year"], row["territory"],
                row["source_id"], row["title"], row["institution"], row["path"],
                coverage=(row["year"], row["year"]),
            )
        result = results[row["source_id"]]
        result.coverage = (result.coverage[0], row["year"])
        if row["year"] in years:
            result.points.append((row["year"], row["value"], row["location"]))
    for result in results.values():
        found = {year for year, _, _ in result.points}
        result.missing = [year for year in years if year not in found]
    return list(results.values())
