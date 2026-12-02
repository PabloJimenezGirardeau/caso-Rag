# Ejecutar en el equipo con GPU

Pasos para el ordenador de la universidad (Windows con GPU NVIDIA). Todo queda dentro de la carpeta del proyecto.

## 1. Comprobar la GPU

```powershell
nvidia-smi
```

Anota el modelo, la memoria y la «CUDA Version» que aparece arriba a la derecha.

## 2. Clonar e instalar

```powershell
git clone https://github.com/PabloJimenezGirardeau/caso-Rag.git
cd caso-Rag
git switch feat/corpus
$env:POETRY_CACHE_DIR = "$PWD\.poetry-cache"
poetry install
```

## 3. PyTorch con CUDA

Lo que instala Poetry en Windows solo usa la CPU. En [pytorch.org](https://pytorch.org/get-started/locally/) elige Windows, Pip y una versión de CUDA igual o inferior a la de `nvidia-smi`, y copia la dirección `--index-url` que te dé. Por ejemplo, para CUDA 12.8:

```powershell
poetry run python -m pip install --no-cache-dir --no-deps --force-reinstall torch==2.15.0 --index-url https://download.pytorch.org/whl/cu128
poetry run python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

Tiene que acabar en `True`.

## 4. Modelo y datos

```powershell
poetry run python scripts/download_model.py
```

Los datos no están en git. Hay dos opciones:

- **Copiarlos** (recomendado): copia la carpeta `data\raw` del portátil a la misma ruta en este equipo. Así los archivos son idénticos.
- **Descargarlos aquí**: `poetry run python scripts/download.py`. Si alguno ha cambiado en la fuente, el script lo dice y no lo acepta.

## 5. Construir y medir

```powershell
poetry run python scripts/build.py --permitir-faltantes
poetry run python scripts/benchmark_embeddings.py
```

Pega la salida de los dos comandos. El resultado queda también en `evaluation/benchmarks/`.

## En un equipo compartido

No inicies sesión en GitHub en un ordenador que usan otras personas. Basta con pegar la salida o copiar `evaluation/benchmarks/` a una memoria USB.
