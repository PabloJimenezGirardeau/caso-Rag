"""Consola: python -m memoria_economica "pregunta"."""

import argparse
import sys
import time

from memoria_economica.config import database_path
from memoria_economica.database import open_read_only
from memoria_economica.engine import Engine, render


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="memoria_economica", description=__doc__)
    parser.add_argument("pregunta")
    parser.add_argument("--detalle", action="store_true", help="Muestra clasificación y tiempo")
    args = parser.parse_args()
    try:
        engine = Engine(open_read_only(database_path()))
    except (FileNotFoundError, ValueError) as error:
        parser.error(str(error))
    start = time.perf_counter()
    answer = engine.ask(args.pregunta)
    elapsed = time.perf_counter() - start
    print(render(answer))
    if args.detalle:
        q = answer.query
        print(
            f"\n[{answer.status} · {q.kind} · indicadores {[i['clave'] for i in q.indicators]} · "
            f"territorios {q.territories} · años {q.years} · similitud {answer.similarity:.2f} · {elapsed * 1000:.0f} ms]"
        )
        for p in answer.discarded:
            score = f"{p.score:.2f}" if p.score is not None else "solo palabras"
            print(f"  descartado: [{p.source_id}] {p.location} ({score})")


if __name__ == "__main__":
    main()
