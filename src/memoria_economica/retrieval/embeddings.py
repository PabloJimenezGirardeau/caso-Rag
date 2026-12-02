"""Embeddings con transformers y búsqueda exacta por coseno.

Se usa transformers y no sentence-transformers: el cálculo es el mismo (media de los
vectores de los tokens) y evita depender de scikit-learn.
"""

import os
from functools import lru_cache

import numpy as np

from memoria_economica.config import model_path, settings

# Al responder no se accede a internet: el modelo solo se lee del disco.
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
# Sin barras de progreso: la carga del modelo es un paso interno.
os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"


def device() -> str:
    """La GPU si hay una disponible; si no, la CPU. El resultado es el mismo salvo diferencias mínimas de redondeo."""
    import torch

    return "cuda" if torch.cuda.is_available() else "cpu"


@lru_cache(maxsize=1)
def load_model():
    from transformers import AutoModel, AutoTokenizer
    from transformers.utils import logging as transformers_logging

    transformers_logging.disable_progress_bar()
    path = model_path()
    if not (path / "model.safetensors").exists():
        raise FileNotFoundError("Falta el modelo. Ejecuta antes scripts/download_model.py.")
    return AutoTokenizer.from_pretrained(path), AutoModel.from_pretrained(path).eval().to(device())


def count_tokens(text: str) -> int:
    tokenizer, _ = load_model()
    return len(tokenizer(text, truncation=False, verbose=False)["input_ids"])


def embed(texts: list[str], batch: int = 32) -> np.ndarray:
    """Vectores normalizados: el producto escalar es la similitud coseno."""
    import torch

    tokenizer, model = load_model()
    parts = []
    for start in range(0, len(texts), batch):
        inputs = tokenizer(
            texts[start : start + batch],
            padding=True,
            truncation=True,
            max_length=settings()["embeddings"]["max_tokens"],
            return_tensors="pt",
        ).to(device())
        with torch.no_grad():
            hidden = model(**inputs).last_hidden_state
        mask = inputs["attention_mask"].unsqueeze(-1).to(hidden.dtype)
        mean = (hidden * mask).sum(dim=1) / mask.sum(dim=1).clamp(min=1e-9)
        parts.append(torch.nn.functional.normalize(mean, dim=1).cpu().numpy())
    return np.vstack(parts).astype(np.float32)


def search(vectors: np.ndarray, question: str, k: int) -> list[tuple[int, float]]:
    """Búsqueda exacta: con unos miles de trozos no hace falta un índice aproximado."""
    similarity = vectors @ embed([question])[0]
    order = np.argsort(-similarity)[:k]
    return [(int(i), float(similarity[i])) for i in order]
