"""División de los bloques en trozos sin perder la ubicación."""

from memoria_economica.ingestion.readers import Block


def split(block: Block, words: int, overlap: int) -> list[Block]:
    """Ventanas de palabras dentro de un mismo bloque, para que la cita sea exacta."""
    if not 0 <= overlap < words:
        raise ValueError("El solapamiento debe ser menor que el tamaño.")
    tokens = block.text.split()
    chunks = []
    for start in range(0, len(tokens), words - overlap):
        chunks.append(Block(block.location, " ".join(tokens[start : start + words])))
        if start + words >= len(tokens):
            break
    return chunks
