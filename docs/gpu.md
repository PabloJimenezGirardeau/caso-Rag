# Ejecutar en el PC de la universidad (GPU AMD con ROCm, Linux)

El PC de la universidad tiene una GPU AMD y Linux. PyTorch la usa a través de ROCm y la ve como si fuera `cuda`, así que el código del proyecto no cambia. Todo se instala dentro de la carpeta del proyecto.

## 1. Clonar y preparar el entorno

```bash
git clone https://github.com/PabloJimenezGirardeau/caso-Rag.git
cd caso-Rag
git switch feat/corpus
python3 --version            # el proyecto usa Python 3.12
python3 -m venv .venv
source .venv/bin/activate
```

## 2. PyTorch para ROCm

Es la versión que ya funcionó en este PC con el caso del cáncer:

```bash
pip install --no-cache-dir torch==2.9.1 --index-url https://download.pytorch.org/whl/rocm6.4
```

El resto de librerías, sin dejar que se cambie PyTorch:

```bash
pip install --no-cache-dir --no-deps -e .
pip install --no-cache-dir transformers numpy pypdf openpyxl pytest
```

## 3. Variables de la GPU

En cada terminal nueva, antes de usar Python. Son propias de esta GPU: sin la segunda, falla.

```bash
export HSA_OVERRIDE_GFX_VERSION=10.3.0
export HSA_ENABLE_SDMA=0
python -c "import torch; print(torch.__version__, torch.version.hip, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

Tiene que salir `True` y el nombre de la GPU.

## 4. Modelo y datos

```bash
python scripts/download_model.py
```

Los datos no están en git. Copia la carpeta `data/raw` del portátil a la misma ruta en este PC, así los archivos son idénticos. Si no puedes, `python scripts/download.py` los descarga y rechaza los que hayan cambiado en la fuente.

## 5. Construir y medir

```bash
python scripts/build.py --permitir-faltantes
python scripts/benchmark_embeddings.py
```

Pega la salida de los dos comandos. El resultado queda también en `evaluation/benchmarks/`.

## Antes de ejecutar algo nuevo

`git pull`, y que el portátil haya hecho push antes.

## Al dejar de usar el PC

Si la cuenta de GitHub quedó iniciada en VS Code, ciérrala y revoca el acceso en GitHub (Settings → Applications).

## Si algún día es un equipo Windows con NVIDIA

`nvidia-smi` indica la versión de CUDA. Después de `poetry install`, se reinstala PyTorch con la dirección que dé [pytorch.org](https://pytorch.org/get-started/locally/) para esa versión, con `--no-deps`. No hacen falta las variables del paso 3.
