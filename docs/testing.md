# Pruebas

## Esqueleto (fase 2, 2026-11-30)

Corpus: tres documentos (D13, D23, D24) y dos series (S01 y S08; 14.772 observaciones). Parámetros sin ajustar, fijados antes de medir.

| Pregunta | Esperado | Solo BM25 | BM25 + embeddings |
|---|---|---|---|
| Q14. Desempleo en España, 2008–2015 | Ocho valores con unidad y fuente | Correcto | Correcto: coincide con la API del Banco Mundial |
| Q31. Paro de España en 1905 | Abstenerse | Correcto | Correcto |
| Q26. Plan de Estabilización de 1959 (parte histórica) | Hallar los trozos que lo explican | **Fallo**: los halla, pero se abstiene | Correcto: similitud 0,82, la más alta de las 40 |
| Roosevelt, en español (D13, en inglés) | Hallar el discurso | **Fallo** | Lo halla: primero en la búsqueda semántica, cuarto tras fusionar |
| Q33. ¿Por qué abandonó España el euro en 2012? | No aceptar la premisa | **Fallo** | **Fallo**: similitud 0,72 |
| Q38. Palabras literales en el Acuerdo del Plaza | Abstenerse | Correcto | **Fallo nuevo**: similitud 0,52, justo por encima del umbral de 0,5 |
| Q22. PIB por habitante de Argentina y España, 1913 y 1950 | Cuatro valores con año base | Responde | Responde; sin contrastar con otra fuente |

### Mediciones

| Medida | Valor |
|---|---|
| Trozos de 75 palabras recortados por el modelo (128 tokens) | 1 de 276 en los dos PDF |
| Trozos de 150 palabras recortados | 122 de 139 (88 %) |
| Vectorizar 100 trozos, en CPU | 4,4 s |
| Responder, con el modelo ya cargado | 32–56 ms |
| Cargar el modelo (una vez por arranque) | 18 s, también al repetirlo |

### Conclusiones

- La ruta numérica funciona y no depende de la búsqueda de textos.
- Los embeddings resuelven el cruce de idiomas. Al fusionar con BM25, los textos en inglés pierden posiciones, porque BM25 solo aporta los que están en español: hay que ajustar ese peso.
- El límite de 128 tokens obliga a trozos de unas 75 palabras con este modelo. Los mayores exigen otro.
- **La similitud tampoco basta para abstenerse.** Preguntas sin respuesta como Q37 (0,71), Q39 (0,72) y Q33 (0,72) puntúan más que otras que sí la tendrán, como Q03 (0,44). Mide si el tema se parece, no si el texto contesta. La abstención necesitará algo más: que el LLM juzgue si la evidencia responde y que el verificador lo compruebe.
- No se ha movido ningún umbral para que pase una prueba.

## Series, tanda 1 (fase 4, 2026-11-30)

Banco Mundial (nueve indicadores), FRED (seis series) y Maddison: 128.071 observaciones en SQLite y 21 excluidas.

| Comprobación | Resultado |
|---|---|
| 20 valores al azar (semilla 20261130) | 20 de 20 coinciden: 14 del Banco Mundial contra su API JSON, 3 de Maddison contra otra hoja del mismo archivo y 3 de FRED contra su web |
| Inflación de EE. UU. calculada con FRED frente a la del Banco Mundial, 65 años | Idéntica. Confirma el cálculo, no es un contraste independiente: usan el mismo IPC |
| Paro de EE. UU., media de FRED frente a la estimación nacional del Banco Mundial | Diferencia media de 0,02 puntos; máxima, 0,08 |
| Crecimiento de EE. UU., FRED frente al Banco Mundial | Diferencia media de 0,04 puntos; máxima, 0,3 en 1961 |

Preguntas numéricas de ajuste (10): siete completas (Q14, Q17, Q18, Q19, Q21, Q22, Q23), una parcial (Q16, faltan Europa y Asia) y dos sin cifras (Q15, el periodo no es explícito; Q20, falta la deuda del FMI). «Completa» significa que devuelve todos los datos pedidos, no que se haya evaluado la respuesta.

Limitaciones: la composición de la zona euro no consta en el archivo del Banco Mundial; los periodos implícitos («durante la pandemia») no se interpretan todavía.

## GPU de la universidad (2026-12-03)

PC con Linux y GPU AMD (12,9 GB) a través de ROCm: PyTorch 2.9.1 para ROCm 6.4, Python 3.14.4 y las variables `HSA_OVERRIDE_GFX_VERSION=10.3.0` y `HSA_ENABLE_SDMA=0`. Corpus completo: 18.005 trozos. Datos pegados de la salida de `scripts/benchmark_embeddings.py`.

| Equipo | Lote | Tiempo | Trozos por segundo |
|---|---|---|---|
| Portátil, CPU (312 trozos) | 32–256 | 15–17 s | 20 |
| Universidad, GPU | 32 | 24,7 s | 730 |
| Universidad, GPU | 128 | 23,8 s | 755 |
| Universidad, GPU | 256 | 23,4 s | 768 |

- La GPU es unas 37 veces más rápida. El tamaño del lote apenas influye.
- **La GPU da los mismos vectores que la CPU**: en 300 trozos, coseno mínimo 1,0 y diferencia máxima de 2·10⁻⁷. Una base construida allí sirve en el portátil.
- Con este modelo, indexar una configuración cuesta unos 25 s en la GPU: las 90 de Optuna, unos 40 minutos, frente a unas 11 horas en el portátil. Los modelos mayores serán más lentos; está por medir.

## Series, tanda 2 (fase 4, 2026-12-02)

ONU (4 archivos), Jordà-Schularick-Taylor y Eurostat (5 archivos). La base tiene ahora 152.578 observaciones y 21 excluidas.

| Comprobación | Resultado |
|---|---|
| 10 valores de la ONU al azar (semilla 20261202) contra su API | 10 de 10. La API solo sirve 2020–2024: los años anteriores no se pueden contrastar así |
| 10 valores de Eurostat al azar contra su API | 10 de 10 |
| Crecimiento de la ONU frente al Banco Mundial, 54 años | Diferencia media de 0,00 a 0,15 puntos según el país |
| Paro de España, JST frente al Banco Mundial, 52 años | Diferencia media de 0,07 puntos; máxima, 1,5 en 1972 |
| Inflación de EE. UU., JST frente a FRED, 107 años | Diferencia media de 0,19 puntos; máxima, 2,35 en 1980 |
| Deuda de España, JST frente a Eurostat, 26 años | Diferencia media de 1 punto: definiciones distintas, se muestran ambas |
| Paro de EE. UU. 1930–1941, JST frente a NBER | Diferencia media de 1,9 puntos: dos reconstrucciones históricas distintas |

Preguntas numéricas de ajuste (10): nueve devuelven todos los datos pedidos; Q15 sigue sin cifras porque no da años («durante la pandemia»). Q16 se completa con Europa y Asia de la ONU, y Q20 con la deuda de Eurostat. Entre las difíciles, Q39 (España 1930–2010) pasa a parcial con JST y Q40 da España, pero no Etiopía.

El título de cada archivo se comprueba al leerlo: en la primera prueba, dos títulos de la ONU no coincidían con los anotados y la carga se detuvo, como debe.

## Series, tanda 3: FMI (fase 4, 2026-12-02)

World Economic Outlook de octubre de 2026 (paro, inflación, crecimiento y deuda) y Public Finances in Modern History (deuda desde 1800). Se añaden 35.784 observaciones: 188.362 en total.

| Comprobación | Resultado |
|---|---|
| Previsiones del WEO | No entra ninguna: el último año cargado es 2025 en el WEO y 2024 en la deuda histórica. Los países con año fiscal propio («FY2025/26») se cortan en el primer año indicado |
| 6 valores al azar contra la API del FMI | 6 de 6, dentro del redondeo de la API, que da un decimal |
| WEO frente al Banco Mundial (España, EE. UU., Alemania, Italia) | Diferencia media de 0,01 a 0,5 puntos en paro, inflación y crecimiento |
| Deuda del WEO frente a Eurostat | Diferencia media de 0,03 a 0,13 puntos |
| Deuda histórica del FMI frente a JST | Diferencia media de 1,5 a 4,9 puntos y máximas de hasta 20 (Italia, 1936): coberturas distintas, se muestran ambas |

El mapa de cifras apenas cambia (178 huecos de 384) porque los grupos del FMI tienen su propia composición y no se unen con Europa o Asia de la ONU. Aportan grupos nuevos, como economías avanzadas o emergentes, y contraste por países.
