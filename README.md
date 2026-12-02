# La memoria económica

Asistente que responde preguntas sobre historia económica, desde 1900 hasta la actualidad, **con evidencias verificables**. Caso 03 de Machine Learning, UAX, curso 2026–2027.

Combina dos vías: búsqueda en documentos históricos y consultas reproducibles sobre series estadísticas. Cuando la evidencia no basta, responde: «No dispongo de evidencia suficiente para responder».

## Estado

El proyecto está en desarrollo. Hay un **esqueleto** que recorre todo el camino por consola, con las series del Banco Mundial, FRED, Maddison, ONU, Jordà-Schularick-Taylor y Eurostat. Combina búsqueda semántica y por palabras; todavía no usa LLM.

| Fase | Contenido | Estado |
|---|---|---|
| 0 | Bases del repositorio | Hecha |
| 1 | Preguntas de evaluación | En revisión |
| 2 | Esqueleto mínimo de punta a punta | En curso |
| 3 | Corpus: inventario, descarga y control de calidad | Inventario en revisión |
| 4 | Series en base de datos | En curso: Banco Mundial, FRED, Maddison, ONU, Jordà-Schularick-Taylor y Eurostat; falta el FMI |
| 5 | Buscador: ajuste y umbral de abstención | Pendiente |
| 6 | LLM y verificación de citas y cifras | Pendiente |
| 7 | Interfaz web y registro | Pendiente |
| 8 | Evaluación final y documentación | Pendiente |

## Instalación y uso

```bash
poetry install
poetry run python scripts/download_model.py   # modelo de embeddings, dentro de .venv (unos 500 MB)
poetry run python scripts/download.py         # fuentes, en data/raw
poetry run python scripts/build.py            # construye data/processed/memoria.db
poetry run python -m memoria_economica "¿Cómo evolucionó el desempleo en España entre 2008 y 2015?"
poetry run pytest
```

El modelo y las librerías quedan dentro de `.venv`: si se borra, hay que volver a descargarlos. Al responder no se accede a internet.

Con `--detalle` la consola muestra cómo ha clasificado la pregunta y qué textos ha descartado.

## Estructura

```text
├── config/                # ajustes, vocabulario y descargas
├── data/
│   ├── inventory.csv      # inventario de fuentes
│   └── files.csv          # archivos descargados: URL, fecha y huella
├── docs/                  # decisiones, cobertura y pruebas
├── evaluation/            # preguntas de ajuste
├── scripts/               # descargar y construir
├── src/memoria_economica/
│   ├── ingestion/         # leer y trocear documentos
│   ├── series/            # leer y consultar series
│   ├── retrieval/         # búsqueda de textos
│   ├── router.py          # clasifica la pregunta
│   └── engine.py          # une todo
└── tests/
```

Los documentos y datos descargados no se incluyen en el repositorio: cada fuente conserva su licencia. `data/files.csv` registra el origen, la fecha y la huella de cada archivo, y la construcción se detiene si un archivo no coincide con su huella.

## Requisitos

- Python 3.12
- [Poetry](https://python-poetry.org/) 2
