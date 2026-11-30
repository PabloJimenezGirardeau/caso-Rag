# Mapa de cobertura

Qué debe poder responder el sistema y qué fuente lo sustenta. Se rellena con el identificador de cada fuente de `data/inventory.csv`.

- `·` sin revisar.
- `hueco` revisado y sin fuente en la lista actual: el sistema debe abstenerse.

Los episodios e indicadores proceden del enunciado.

## Textos

Objetivo: dos fuentes independientes por casilla. Las comparaciones entre episodios se apoyan en las filas de ambos. `?` asignado por título y resumen, pendiente de leer el documento.

| Episodio | Contexto | Causas | Políticas | Consecuencias |
|---|---|---|---|---|
| Patrón oro | D02?, D03? | D02? | D02?, D03? | D03? |
| Primera Guerra Mundial | D04?, D06? | hueco | D04?, D05?, D06? | D05?, D06?, D08? |
| Economía de entreguerras | D08?, D09? | D01?, D07?, D08? | D01?, D07?, D09? | D07?, D10? |
| Gran Depresión | D12?, D13? | D01?, D10?, D12?, D14? | D01?, D11?, D12?, D13?, D14?, D15?, D48? | D10?, D11?, D14?, D48? |
| Bretton Woods | D16?, D17?, D18? | D17?, D18? | D16?, D17?, D18?, D19? | D17?, D18? |
| Reconstrucción de posguerra | D20?, D21?, D22?, D23?, D24? | D21?, D22? | D20?, D21?, D23? | D20?, D21?, D23?, D24? |
| Crisis del petróleo y estanflación | D24?, D27?, D28? | D25?, D26?, D27? | D27?, D28? | D24?, D25?, D26?, D28? |
| Crisis de deuda latinoamericana | D24?, D29?, D30? | D29?, D30?, D31? | D29?, D30?, D31? | D29? |
| Globalización | D32?, D34? | D32?, D33?, D34? | D32?, D34? | D32?, D33?, D34? |
| Integración europea | D35?, D37?, D38?, D40? | D35?, D40? | D36?, D37?, D38?, D39? | D35?, D36? |
| Creación del euro | D38?, D39?, D42? | D39?, D43? | D38?, D39?, D41?, D42? | D36?, D42?, D43?, D44? |
| Crisis financiera de 2008 | D45?, D46?, D49? | D45?, D46?, D47?, D49? | D46?, D47?, D48?, D49? | D47?, D48?, D49? |
| Crisis de deuda europea | D49?, D50?, D53? | D50?, D52? | D49?, D50?, D51?, D52?, D53? | D50?, D52?, D53? |
| Pandemia de COVID-19 y transformaciones posteriores | D54?, D57? | D55? | D54?, D55?, D56? | D54?, D55?, D57? |

## Cifras

Objetivo: una fuente principal y una de contraste por casilla, en ese orden. Cobertura consultada en cada fuente el 2026-11-30. Los territorios y los cortes temporales los hemos elegido nosotros a partir de las preguntas y episodios del enunciado.

- `*` faltan años del periodo o algún país del grupo.
- `≈` el territorio de la fuente se parece, pero no es el mismo.
- `?` documentado por la fuente, pendiente de comprobar al abrir el archivo.

Avisos:

- El Banco Mundial (`S01`) publica dos tasas de desempleo, la nacional y la modelizada por la OIT. No se mezclan en una misma serie.
- El WEO (`S02`) incluye previsiones. Solo se ha contado hasta 2025 y los últimos años pueden ser estimaciones.
- La deuda del Banco Mundial es del gobierno central y no se usa para «Deuda pública».
- La serie de deuda de FRED (`S10`) es la federal en manos del público, no la bruta: no se cuenta en este mapa.
- El Banco Mundial no detalla en el archivo qué países forman la zona euro: falta documentarlo.
- `S11` ofrece países de América Latina, no el agregado.
- El periodo `2000–hoy` se considera completo si llega a 2024.

### PIB nominal

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S09? | S09? | S09? | S01, S05*, S09? | S01, S05, S02, S09? | S01, S05, S02, S09? |
| EE. UU. | S09? | S09? | S09? | S01, S05*, S09? | S01, S05, S02, S09? | S01, S05, S02, S09? |
| Alemania, Francia, Italia y Reino Unido | S09? | S09? | S09? | S01, S05*, S09? | S01, S05, S02, S09? | S01, S05, S02, S09? |
| Zona euro | hueco | hueco | hueco | S01 | S01, S02* | S01, S02 |
| Europa | hueco | hueco | hueco | S05* | S05, S02≈ | S05, S02≈ |
| América Latina | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |
| Asia | hueco | hueco | hueco | S05* | S05, S02≈ | S05, S02≈ |
| Mundo | hueco | hueco | hueco | S01, S05* | S01, S05, S02 | S01, S05, S02 |

### PIB real

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S08? | S08? | S08? | S01, S05*, S08? | S01, S05, S07*, S08? | S01, S05, S07, S08? |
| EE. UU. | S08? | S10*, S08? | S10, S08? | S01, S05*, S10, S08? | S01, S05, S10, S08? | S01, S05, S10, S08? |
| Alemania, Francia, Italia y Reino Unido | S08? | S08? | S08? | S01, S05*, S07*, S08? | S01, S05, S07*, S08? | S01, S05, S07*, S08? |
| Zona euro | hueco | hueco | hueco | S01 | S01, S07* | S01, S07 |
| Europa | S08? | S08? | S08? | S05*, S08? | S05, S08? | S05, S08? |
| América Latina | S08? | S08? | S08? | S01, S05*, S08? | S01, S05, S08? | S01, S05, S08? |
| Asia | S08? | S08? | S08? | S05*, S08? | S05, S08? | S05, S08? |
| Mundo | S08? | S08? | S08? | S01, S05*, S08? | S01, S05, S08? | S01, S05, S08? |

### Crecimiento del PIB

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S08? | S08? | S08? | S01*, S05*, S08? | S01, S02, S05, S08? | S01, S02, S05, S08? |
| EE. UU. | S08? | S10*, S08? | S10, S08? | S01*, S05*, S10, S08? | S01, S02, S05, S10 | S01, S02, S05, S10 |
| Alemania, Francia, Italia y Reino Unido | S08? | S08? | S08? | S01*, S05*, S08? | S01, S02, S05, S08? | S01, S02, S05, S08? |
| Zona euro | hueco | hueco | hueco | S01* | S01, S02* | S01, S02 |
| Europa | S08? | S08? | S08? | S05*, S08? | S02≈, S05, S08? | S02≈, S05, S08? |
| América Latina | S08? | S08? | S08? | S01*, S05*, S08? | S01, S05, S08? | S01, S05, S08? |
| Asia | S08? | S08? | S08? | S05*, S08? | S02≈, S05, S08? | S02≈, S05, S08? |
| Mundo | S08? | S08? | S08? | S01*, S05*, S08? | S01, S02, S05, S08? | S01, S02, S05, S08? |

### PIB por habitante

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S08? | S08? | S08? | S01, S05*, S08? | S01, S05, S07*, S08? | S01, S05, S07, S08? |
| EE. UU. | S08? | S08? | S08? | S01, S05*, S08? | S01, S05, S08? | S01, S05, S08? |
| Alemania, Francia, Italia y Reino Unido | S08? | S08? | S08? | S01, S05*, S07*, S08? | S01, S05, S07*, S08? | S01, S05, S07*, S08? |
| Zona euro | hueco | hueco | hueco | S01 | S01, S07* | S01, S07 |
| Europa | S08? | S08? | S08? | S05*, S08? | S05, S08? | S05, S08? |
| América Latina | S08?, S11? | S08?, S11? | S08?, S11? | S01, S05*, S08?, S11? | S01, S05, S08? | S01, S05, S08? |
| Asia | S08? | S08? | S08? | S05*, S08? | S05, S08? | S05, S08? |
| Mundo | S08? | S08? | S08? | S01, S05*, S08? | S01, S05, S08? | S01, S05, S08? |

### Inflación

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S09? | S09? | S09? | S01, S09? | S01, S02, S07*, S09? | S01, S02, S07, S09? |
| EE. UU. | S10*, S09? | S10, S09? | S10, S09? | S01, S10, S09? | S01, S02, S10, S09? | S01, S02, S10, S09? |
| Alemania, Francia, Italia y Reino Unido | S09? | S09? | S09? | S01, S09? | S01, S02, S07*, S09? | S01, S02, S07*, S09? |
| Zona euro | hueco | hueco | hueco | S01 | S01, S02* | S01, S02, S07* |
| Europa | hueco | hueco | hueco | hueco | S02≈ | S02≈ |
| América Latina | S11? | S11? | S11? | S01*, S11? | S01 | S01 |
| Asia | hueco | hueco | hueco | hueco | S02≈ | S02≈ |
| Mundo | hueco | hueco | hueco | hueco | S01*, S02 | S01, S02 |

### Desempleo

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S09? | S09? | S09? | S01*, S09? | S01, S02, S07*, S09? | S01, S02, S07, S09? |
| EE. UU. | S09? | S10*, S09? | S10*, S09? | S01, S10, S09? | S01, S02, S10, S09? | S01, S02, S10, S09? |
| Alemania, Francia, Italia y Reino Unido | S09? | S09? | S09? | S01*, S09? | S01*, S02, S07*, S09? | S01, S02, S07*, S09? |
| Zona euro | hueco | hueco | hueco | hueco | S01*, S02* | S01, S02, S07 |
| Europa | hueco | hueco | hueco | hueco | hueco | hueco |
| América Latina | hueco | hueco | hueco | hueco | S01* | S01 |
| Asia | hueco | hueco | hueco | hueco | hueco | hueco |
| Mundo | hueco | hueco | hueco | hueco | S01* | S01 |

### Deuda pública

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S03, S04, S09? | S03*, S04*, S09? | S03, S04*, S09? | S03, S04*, S09? | S03, S02, S07*, S04 | S03, S02, S07, S04* |
| EE. UU. | S04, S09? | S03*, S04, S09? | S03, S04, S09? | S03, S04*, S09? | S03, S04, S09? | S03, S02*, S04* |
| Alemania, Francia, Italia y Reino Unido | S03, S04, S09? | S03*, S04*, S09? | S03*, S04*, S09? | S03, S04*, S09? | S03, S02*, S07*, S04 | S03, S02, S07*, S04* |
| Zona euro | hueco | hueco | hueco | hueco | S02*, S07* | S02, S07 |
| Europa | hueco | hueco | hueco | hueco | S02*≈ | S02≈ |
| América Latina | hueco | hueco | hueco | hueco | hueco | hueco |
| Asia | hueco | hueco | hueco | hueco | hueco | S02≈ |
| Mundo | hueco | hueco | hueco | hueco | hueco | S02* |

### Comercio exterior

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S06?, S09? | S06?, S09? | S06?, S09? | S01*, S05*?, S09? | S01, S05?, S09? | S01, S05?, S09? |
| EE. UU. | S06?, S09? | S06?, S09? | S06?, S09? | S01*, S05*?, S09? | S01, S05?, S09? | S01, S05?, S09? |
| Alemania, Francia, Italia y Reino Unido | S06?, S09? | S06?, S09? | S06?, S09? | S01*, S05*?, S09? | S01, S05?, S09? | S01, S05?, S09? |
| Zona euro | hueco | hueco | hueco | S01* | S01 | S01 |
| Europa | S06? | S06? | S06? | S05*? | S05? | S05? |
| América Latina | S06?, S11? | S06?, S11? | S06?, S11? | S01, S05*?, S11? | S01, S05? | S01, S05? |
| Asia | S06? | S06? | S06? | S05*? | S05? | S05? |
| Mundo | S06? | S06? | S06? | S01*, S05*? | S01, S05? | S01, S05? |
