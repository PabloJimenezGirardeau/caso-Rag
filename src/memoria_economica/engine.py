"""Une las piezas: pregunta → clasificación → evidencias → respuesta."""

import sqlite3
from dataclasses import dataclass, field

import numpy as np

from memoria_economica.config import INSUFFICIENT_EVIDENCE, settings, vocabulary
from memoria_economica.retrieval import embeddings
from memoria_economica.retrieval.bm25 import BM25
from memoria_economica.retrieval.hybrid import fuse
from memoria_economica.router import Query, classify
from memoria_economica.series.query import SeriesResult, query, rank


@dataclass(frozen=True)
class Passage:
    source_id: str
    title: str
    institution: str
    location: str
    text: str
    score: float | None  # coseno; vacío si solo lo halló la búsqueda por palabras


@dataclass
class Answer:
    question: str
    query: Query
    status: str = "sin_evidencia"  # "respondida", "parcial" o "sin_evidencia"
    series: list[SeriesResult] = field(default_factory=list)
    contrast: list[SeriesResult] = field(default_factory=list)  # otras series del mismo concepto
    passages: list[Passage] = field(default_factory=list)
    discarded: list[Passage] = field(default_factory=list)  # hallados, pero sin respaldo suficiente
    similarity: float = 0.0  # coseno del trozo más parecido
    unknown: list[str] = field(default_factory=list)


class Engine:
    def __init__(self, db: sqlite3.Connection) -> None:
        self.db = db
        self.chunks = db.execute(
            """SELECT c.source_id, s.title, s.institution, c.location, c.text
               FROM chunks c JOIN sources s USING (source_id) ORDER BY c.chunk_id"""
        ).fetchall()
        options = settings()["busqueda"]
        self.bm25 = BM25([c["text"] for c in self.chunks], options["k1"], options["b"])
        self.vectors = self._load_vectors()

    def _load_vectors(self) -> np.ndarray:
        stored = dict(self.db.execute("SELECT key, value FROM metadata").fetchall())
        options = settings()["embeddings"]
        if any(stored.get(key) != options[key] for key in ("modelo", "revision")):
            raise ValueError("La base se construyó con otro modelo. Ejecuta scripts/build.py.")
        rows = self.db.execute("SELECT vector FROM embeddings ORDER BY chunk_id").fetchall()
        return np.vstack([np.frombuffer(row["vector"], dtype=np.float32) for row in rows])

    def ask(self, question: str) -> Answer:
        answer = Answer(question, classify(question))
        if answer.query.kind in ("numerica", "mixta"):
            self._numbers(answer)
        if answer.query.kind in ("historica", "mixta"):
            self._passages(answer)
        if answer.series or answer.passages:
            answer.status = "parcial" if answer.unknown else "respondida"
        return answer

    def _numbers(self, answer: Answer) -> None:
        q = answer.query
        if not q.territories or not q.years:
            answer.unknown.append("cifras: la pregunta no concreta territorio o años reconocibles")
            return
        for indicator in q.indicators:
            for territory in q.territories:
                entry = vocabulary()["territorios"][territory]
                label = f"{indicator['clave']} ({entry['nombre']})"
                # Un mismo nombre puede corresponder a territorios de varias fuentes.
                results = rank([r for t in entry.get("ids", [territory]) for r in query(self.db, indicator["clave"], t, q.years)])
                if not results:
                    answer.unknown.append(f"{label}: no hay serie en las fuentes")
                    continue
                main, *others = results
                if main.points:
                    answer.series.append(main)
                    answer.contrast += [other for other in others if other.points]
                if main.missing:
                    excluded = self._excluded(main.indicator_id, main.territory_id) & set(main.missing)
                    absent = [year for year in main.missing if year not in excluded]
                    start, end = main.coverage
                    if absent:
                        answer.unknown.append(
                            f"{label}: sin dato en {years_label(absent)} ({main.source_id} cubre {start}–{end})"
                        )
                    if excluded:
                        answer.unknown.append(
                            f"{label}: {years_label(sorted(excluded))} excluido, {main.source_id} publica un cero imposible"
                        )

    def _excluded(self, indicator_id: str, territory: str) -> set[int]:
        rows = self.db.execute(
            "SELECT year FROM exclusions WHERE indicator_id = ? AND territory_id = ?", (indicator_id, territory)
        )
        return {row["year"] for row in rows}

    def _passages(self, answer: Answer) -> None:
        options = settings()["busqueda"]
        semantic = embeddings.search(self.vectors, answer.question, options["candidatos"])
        lexical = self.bm25.search(answer.question, options["candidatos"])
        order = fuse(
            [[i for i, _ in semantic], [h.index for h in lexical]],
            options["constante_rrf"],
            options["resultados"],
        )
        answer.similarity = semantic[0][1] if semantic else 0.0
        cosine = dict(semantic)
        found = []
        for index in order:
            c = self.chunks[index]
            found.append(
                Passage(c["source_id"], c["title"], c["institution"], c["location"], c["text"], cosine.get(index))
            )
        if answer.similarity < options["similitud_minima"]:
            answer.unknown.append("explicación: los textos hallados no se parecen lo suficiente a la pregunta")
            answer.discarded = found
        else:
            answer.passages = found


def number(value: float) -> str:
    """Formato español con dos decimales: es el redondeo declarado."""
    return f"{value:,.2f}".replace(",", " ").replace(".", ",")


def years_label(years: list[int]) -> str:
    """Rango solo si los años son seguidos; si no, se enumeran."""
    if len(years) > 1 and years == list(range(years[0], years[-1] + 1)):
        return f"{years[0]}–{years[-1]}"
    return ", ".join(map(str, years))


def render_series(s: SeriesResult) -> list[str]:
    base = f" · año base {s.base_year}" if s.base_year else ""
    group = ""
    if s.territory_kind == "agregado":
        group = (" (regiones M49 de la ONU)" if s.territory_id.startswith("M49_")
                 else " (grupo del FMI, con su propia composición)" if s.territory_id.startswith("FMI_")
                 else "" if s.source_id == "S07" else " (agregado de la fuente; composición no detallada en el archivo)")
    years = [p.year for p in s.points]
    lines = [f"{s.indicator} · {s.territory}{group} · {years_label(years)} · {s.unit}{base}"]
    for p in s.points:
        calculated = f" · {p.method}" if p.method else ""
        lines.append(f"  {p.year}: {number(p.value)}   [{s.source_id}, {p.location}{calculated}]")
    if change := s.change():
        lines.append(f"  Variación entre {years[0]} y {years[-1]}: {number(change[0])} {change[1]} (calculada)")
    lines.append(f"  Fuente: [{s.source_id}] {s.source}, {s.institution} · {s.path}\n")
    return lines


def render(answer: Answer) -> str:
    if answer.status == "sin_evidencia":
        return "\n".join([INSUFFICIENT_EVIDENCE + "."] + [f"  - {reason}" for reason in answer.unknown])
    lines = []
    for s in answer.series:
        lines += render_series(s)
    if answer.contrast:
        lines.append("Contraste con otras series (no se mezclan con las anteriores):")
        for s in answer.contrast:
            lines += ["  " + line for line in render_series(s)]
    for n, p in enumerate(answer.passages, 1):
        lines.append(f"({n}) [{p.source_id}] {p.title}, {p.institution} · {p.location}\n    {p.text}\n")
    if answer.unknown:
        lines.append("Lo que no puedo justificar:")
        lines += [f"  - {reason}" for reason in answer.unknown]
    return "\n".join(lines)
