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
