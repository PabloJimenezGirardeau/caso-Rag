"""Mide cuánto tarda en vectorizar el corpus y si la GPU da los mismos vectores que la CPU.

Uso: python scripts/benchmark_embeddings.py
Necesita haber ejecutado antes scripts/download_model.py y scripts/build.py.
Escribe evaluation/benchmarks/<dispositivo>_<fecha>.json. No guarda el nombre del equipo.
"""

import json
import os
import platform
import sys
import time
from datetime import date

import numpy as np

from memoria_economica.config import ROOT, database_path, settings
from memoria_economica.database import open_read_only
from memoria_economica.retrieval import embeddings

SAMPLE = 300  # trozos para comparar GPU y CPU


def timed(texts: list[str], batch: int) -> tuple[float, np.ndarray]:
    start = time.perf_counter()
    vectors = embeddings.embed(texts, batch=batch)
    if embeddings.device() == "cuda":
        import torch

        torch.cuda.synchronize()
    return time.perf_counter() - start, vectors


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    import torch

    texts = [row["text"] for row in open_read_only(database_path()).execute("SELECT text FROM chunks ORDER BY chunk_id")]
    result = {
        "fecha": date.today().isoformat(),
        "modelo": settings()["embeddings"]["modelo"],
        "python": platform.python_version(),
        "torch": torch.__version__,
        "cuda_de_torch": torch.version.cuda,
        "rocm_de_torch": getattr(torch.version, "hip", None),
        "variables_amd": {k: os.environ.get(k) for k in ("HSA_OVERRIDE_GFX_VERSION", "HSA_ENABLE_SDMA")},
        "dispositivo": embeddings.device(),
        "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "memoria_gpu_gb": round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1) if torch.cuda.is_available() else None,
        "hilos_cpu": os.cpu_count(),
        "trozos": len(texts),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

    start = time.perf_counter()
    embeddings.load_model()
    result["carga_modelo_s"] = round(time.perf_counter() - start, 1)
    timed(texts[:64], 32)  # calentamiento

    result["pruebas"] = []
    for batch in (32, 128, 256):
        seconds, _ = timed(texts, batch)
        row = {"lote": batch, "segundos": round(seconds, 1), "trozos_por_segundo": round(len(texts) / seconds)}
        result["pruebas"].append(row)
        print(f"lote {batch:>3}: {row['segundos']:>7} s · {row['trozos_por_segundo']:>6} trozos/s")
        if result["dispositivo"] == "cuda":
            result.setdefault("memoria_gpu_max_gb", 0)
            result["memoria_gpu_max_gb"] = max(result["memoria_gpu_max_gb"], round(torch.cuda.max_memory_allocated() / 1e9, 2))

    # ¿La GPU da los mismos vectores que la CPU? Se compara una muestra.
    if result["dispositivo"] == "cuda":
        sample = texts[:: max(1, len(texts) // SAMPLE)][:SAMPLE]
        _, on_gpu = timed(sample, 32)
        embeddings.device = lambda: "cpu"
        embeddings.load_model.cache_clear()
        _, on_cpu = timed(sample, 32)
        cosine = np.sum(on_gpu * on_cpu, axis=1)
        result["gpu_frente_a_cpu"] = {
            "trozos": len(sample),
            "coseno_minimo": round(float(cosine.min()), 6),
            "diferencia_maxima": float(np.abs(on_gpu - on_cpu).max()),
        }
        print("GPU frente a CPU:", result["gpu_frente_a_cpu"])

    folder = ROOT / "evaluation" / "benchmarks"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{result['dispositivo']}_{result['fecha']}.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nGuardado en {path.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
