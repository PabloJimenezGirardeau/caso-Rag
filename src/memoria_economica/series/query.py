"""Consulta exacta de series. Sin embeddings ni LLM."""

import sqlite3
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Point:
    year: int
    value: float
    location: str
    method: str  # vacío si es el valor publicado


@dataclass
class SeriesResult:
    indicator_id: str
    indicator: str
    unit: str
    kind: str
    base_year: int | None
    territory: str
    territory_id: str
    territory_kind: str
    priority: int
    source_id: str
    source: str
    institution: str
    path: str
    points: list[Point] = field(default_factory=list)
    missing: list[int] = field(default_factory=list)
    coverage: tuple[int, int] = (0, 0)

    def change(self) -> tuple[float, str] | None:
        """Variación entre el primer y el último año: puntos en tasas, porcentaje en niveles."""
        if len(self.points) < 2:
            return None
        first, last = self.points[0].value, self.points[-1].value
        if self.kind == "tasa":
            return last - first, "puntos porcentuales"
        if first == 0:
            return None
        return 100 * (last / first - 1), "%"


def query(db: sqlite3.Connection, concept: str, territory_id: str, years: list[int]) -> list[SeriesResult]:
    """Variantes de un concepto para un territorio.

    La primera es la principal: la que tiene menos años sin dato y, a igualdad, la de
    mayor prioridad. Las demás sirven de contraste y nunca se mezclan con ella.
    """
    rows = db.execute(
        """SELECT i.indicator_id, i.name, i.unit, i.kind, i.base_year, i.priority,
                  t.name AS territory, t.territory_id, t.kind AS territory_kind, s.source_id, s.title, s.institution,
                  o.path, o.year, o.value, o.location, o.method
           FROM observations o JOIN indicators i USING (indicator_id)
           JOIN territories t USING (territory_id) JOIN sources s USING (source_id)
           WHERE i.concept = ? AND o.territory_id = ? ORDER BY i.priority, o.year""",
        (concept, territory_id),
    ).fetchall()
    results: dict[str, SeriesResult] = {}
    for row in rows:
        if row["indicator_id"] not in results:
            results[row["indicator_id"]] = SeriesResult(
                row["indicator_id"], row["name"], row["unit"], row["kind"], row["base_year"],
                row["territory"], row["territory_id"], row["territory_kind"], row["priority"], row["source_id"], row["title"],
                row["institution"], row["path"], coverage=(row["year"], row["year"]),
            )
        result = results[row["indicator_id"]]
        result.coverage = (result.coverage[0], row["year"])
        if row["year"] in years:
            result.points.append(Point(row["year"], row["value"], row["location"], row["method"]))
    for result in results.values():
        found = {point.year for point in result.points}
        result.missing = [year for year in years if year not in found]
    return rank(list(results.values()))


def rank(results: list[SeriesResult]) -> list[SeriesResult]:
    """La serie con menos años sin dato es la principal; a igualdad, la de mayor prioridad."""
    return sorted(results, key=lambda r: (len(r.missing), r.priority))
