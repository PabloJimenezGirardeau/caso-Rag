"""Descarga el modelo de embeddings dentro del entorno del proyecto (.venv).

Uso: python scripts/download_model.py
Es el único momento en que se accede a Hugging Face: al responder se trabaja sin conexión.
"""

import os
import sys

from memoria_economica.config import model_cache, model_path, settings

# Todo lo que guarde huggingface_hub queda también dentro del entorno.
os.environ["HF_HOME"] = str(model_cache())
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"

from huggingface_hub import snapshot_download  # noqa: E402

PATTERNS = ["config.json", "tokenizer*", "special_tokens_map.json", "unigram.json", "sentencepiece*",
            "model.safetensors", "1_Pooling/config.json"]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    options = settings()["embeddings"]
    print(f"Descargando {options['modelo']} (unos 500 MB)...", flush=True)
    snapshot_download(
        options["modelo"], revision=options["revision"], local_dir=model_path(), allow_patterns=PATTERNS
    )
    size = sum(f.stat().st_size for f in model_path().rglob("*") if f.is_file())
    print(f"{options['modelo']} ({options['revision'][:8]}): {size / 1e6:.0f} MB en {model_path()}")


if __name__ == "__main__":
    main()
