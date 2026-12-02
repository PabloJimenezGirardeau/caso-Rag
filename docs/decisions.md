# Registro de decisiones

**Acordada**: cerrada. **Propuesta**: es la opción de partida y puede cambiar. **Pendiente**: sin decidir.

| N.º | Estado | Decisión | Motivo y límites |
|---|---|---|---|
| 1 | Acordada | Interfaz en HTML, al final del proyecto | La consola y la web usarán el mismo motor, de modo que la interfaz no cambie las respuestas. La clave de una posible API nunca llega al navegador. |
| 2 | Acordada | Preparación directamente en `main`; una rama por fase y PR cuando haya código | `main` debe funcionar siempre: es la versión de la demostración. |
| 3 | Acordada | 20 preguntas reservadas, usadas una sola vez al final | Estiman el rendimiento sin el sesgo del ajuste. Las redactó un agente de IA independiente que recibió solo el enunciado. Se guardan fuera del repositorio. SHA-256: `e0b582a9108ef2c3fec11c3becc6dd742b2d2b87f05e52ded8a0ba7f78a5044a`. Limitaciones: la huella prueba que no cambiaron, no que nadie las leyera, y un modelo del mismo tipo puede tener sesgos parecidos. |
| 4 | Acordada | Las respuestas reservadas las corrige una persona | Escala 0–2 en corrección, fidelidad y completitud, comprobando la fuente citada. |
| 5 | Acordada | Lista de fuentes propia, elegida con el mapa de cobertura | Cada fuente debe cubrir un hueco y pasar el mismo filtro: fiabilidad, texto legible, licencia y cobertura comprobada. |
| 6 | Propuesta | Wikipedia fuera de la base | Es una fuente terciaria. En la fase 5 se medirá si ayuda como apoyo identificado. |
| 7 | Propuesta | Tamaño de chunk por experimento | Se compara el recall con el mismo total de texto recuperado. Los pasajes correctos se marcan por documento y página, no por número de chunk. |
| 8 | Propuesta | Optuna solo para el buscador | El umbral de abstención se elige con la curva de errores y el prompt se revisa leyendo respuestas. |
| 9 | Propuesta | Series en SQLite y cifras calculadas por código | El enunciado exige consultas reproducibles. El LLM no calcula ni genera cifras. |
| 10 | Pendiente | LLM: local o por API | El enunciado exige un único modelo en todo el flujo. |
| 11 | Acordada | 11 conjuntos de series de 8 proveedores, con una principal y una de contraste | Elegidos por cobertura comprobada. FMI y ONU se incluyen por su cobertura de deuda y de agregados continentales. |
| 12 | Propuesta | Material del FMI: descargas puntuales, sin redistribuir los textos | Sus condiciones prohíben la descarga masiva automatizada y el entrenamiento de LLM sin permiso. Si el LLM es por API, debe ser uno que no entrene con lo que se le envía. |
| 13 | Acordada | Esqueleto de punta a punta antes de descargar todo el corpus | Detecta pronto los problemas de encaje. Resultados en `docs/testing.md`. |
| 14 | Propuesta | Procedencia por archivo en `data/files.csv` | Una fuente puede tener varios archivos. La construcción comprueba la huella de cada uno. |
| 15 | Acordada | Librerías y modelos solo dentro de `.venv` | El proyecto queda aislado del resto del equipo. |
| 16 | Propuesta | `transformers` en lugar de `sentence-transformers` | El cálculo es el mismo. En el equipo de desarrollo, el Control de aplicaciones de Windows bloquea una librería de `scikit-learn`, de la que depende la segunda. No se ha desactivado esa protección. |
| 17 | Propuesta | Los ceros imposibles se excluyen y se registran | El Banco Mundial publica un 0 en el comercio de Venezuela de 1991 a 2011: es un dato ausente. Se guarda en la tabla `exclusions` y se explica en la respuesta. |
| 18 | Propuesta | Los valores calculados se marcan | La media anual y la inflación de FRED se calculan con los doce meses. Un año incompleto no se calcula. La respuesta indica el método. |
| 19 | Propuesta | Una serie principal y las demás como contraste | La principal es la que tiene menos huecos y, a igualdad, la de mayor prioridad en `config/series.toml`. Nunca se mezclan variantes. |
| 20 | Propuesta | Indexar en la GPU de la universidad y responder en el portátil | La GPU es unas 37 veces más rápida y da los mismos vectores que la CPU (diferencia máxima de 2·10⁻⁷). |
| 21 | Propuesta | Un nombre de territorio puede reunir varias fuentes | «Zona euro» busca en el Banco Mundial y en las tres definiciones de Eurostat; «Mundo», en el Banco Mundial y la ONU. Se elige una principal y el resto va como contraste, sin mezclarlas. |
| 22 | Propuesta | Las regiones de la ONU son territorios propios | Europa, Asia o América Latina de la ONU siguen la clasificación M49, distinta de la del Banco Mundial: no se unen con sus regiones. |
| 23 | Propuesta | Inflación y comercio de JST se calculan | JST publica el índice de precios y las importaciones, exportaciones y PIB en moneda nacional. Se calculan la variación anual y el peso del comercio, y la respuesta lo indica. |
| 24 | Propuesta | Del WEO solo se cargan los años reales | Cada serie indica su último año con datos reales y lo posterior son previsiones. En los grupos, que no lo indican, se corta en 2024. |
| 25 | Propuesta | Los grupos del FMI son territorios propios | «Economías avanzadas» o «Asia emergente» no equivalen a las regiones de la ONU. Solo se suman donde la definición coincide: mundo, zona euro, UE y América Latina. |
| 26 | Propuesta | La deuda histórica del FMI indica su cobertura | Cada dato dice si es de las administraciones públicas o del gobierno central, porque no son comparables. |
| 27 | Acordada | Descartar la base Historical Public Debt del FMI | Repite institución y datos de Public Finances in Modern History, que llega a 2024; la web no ofrece su descarga completa. |
