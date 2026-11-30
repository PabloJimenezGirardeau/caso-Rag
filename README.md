# La memoria económica

Asistente que responde preguntas sobre historia económica, desde 1900 hasta la actualidad, **con evidencias verificables**. Caso 03 de Machine Learning, UAX, curso 2026–2027.

Combina dos vías: búsqueda en documentos históricos y consultas reproducibles sobre series estadísticas. Cuando la evidencia no basta, responde: «No dispongo de evidencia suficiente para responder».

## Estado

El proyecto está en preparación. **Todavía no hay aplicación que ejecutar.**

| Fase | Contenido | Estado |
|---|---|---|
| 0 | Bases del repositorio | En curso |
| 1 | Preguntas de evaluación | En curso |
| 2 | Esqueleto mínimo de punta a punta | Pendiente |
| 3 | Corpus: inventario, descarga y control de calidad | Pendiente |
| 4 | Series en base de datos | Pendiente |
| 5 | Buscador: ajuste y umbral de abstención | Pendiente |
| 6 | LLM y verificación de citas y cifras | Pendiente |
| 7 | Interfaz web y registro | Pendiente |
| 8 | Evaluación final y documentación | Pendiente |

## Estructura

```text
├── data/
│   └── inventory.csv      # inventario de fuentes
├── docs/
│   ├── coverage.md        # mapa de cobertura
│   └── decisions.md       # decisiones y su justificación
├── evaluation/
│   └── questions.csv      # preguntas de ajuste
└── pyproject.toml         # versión de Python y dependencias
```

Los documentos y datos descargados no se incluyen en el repositorio: cada fuente conserva su licencia. El inventario registra su origen, fecha de descarga y huella.

## Requisitos

- Python 3.12
- [Poetry](https://python-poetry.org/) 2
