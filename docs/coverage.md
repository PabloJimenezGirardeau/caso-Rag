# Mapa de cobertura

Qué debe poder responder el sistema y qué fuente lo sustenta. Se rellena con el identificador de cada fuente de `data/inventory.csv`.

- `·` sin revisar.
- `hueco` revisado y sin fuente en la lista actual: el sistema debe abstenerse.

Los episodios e indicadores proceden del enunciado.

## Textos

Objetivo: dos fuentes independientes por casilla. Las comparaciones entre episodios se apoyan en las filas de ambos. `?` asignado por título y resumen, pendiente de leer el documento. No se cuentan los cuatro documentos inservibles (D01, D18, D39 y D43).

| Episodio | Contexto | Causas | Políticas | Consecuencias |
|---|---|---|---|---|
| Patrón oro | D02?, D03? | D02? | D02?, D03? | D03? |
| Primera Guerra Mundial | D04?, D06?, D62? | D63? | D04?, D05?, D06?, D62? | D05?, D06?, D08?, D62? |
| Economía de entreguerras | D08?, D09? | D07?, D08? | D07?, D09? | D07?, D10? |
| Gran Depresión | D12?, D13? | D10?, D12?, D14? | D11?, D12?, D13?, D14?, D15?, D48? | D10?, D11?, D14?, D48? |
| Bretton Woods | D16?, D17? | D17?, D64? | D16?, D17?, D19?, D64? | D17?, D64? |
| Reconstrucción de posguerra | D20?, D21?, D22?, D23?, D24? | D21?, D22? | D20?, D21?, D23? | D20?, D21?, D23?, D24? |
| Crisis del petróleo y estanflación | D24?, D27?, D28? | D25?, D26?, D27? | D27?, D28? | D24?, D25?, D26?, D28? |
| Crisis de deuda latinoamericana | D24?, D29?, D30? | D29?, D30?, D31? | D29?, D30?, D31? | D29? |
| Globalización | D32?, D34? | D32?, D33?, D34? | D32?, D34? | D32?, D33?, D34? |
| Integración europea | D35?, D37?, D38?, D40?, D60? | D35?, D40? | D36?, D37?, D38?, D58? | D35?, D36? |
| Creación del euro | D38?, D42?, D58?, D60?, D61? | D58?, D59?, D61? | D38?, D41?, D42?, D58?, D60?, D61? | D36?, D42?, D44?, D59? |
| Crisis financiera de 2008 | D45?, D46?, D49? | D45?, D46?, D47?, D49? | D46?, D47?, D48?, D49? | D47?, D48?, D49? |
| Crisis de deuda europea | D49?, D50?, D53? | D50?, D52? | D49?, D50?, D51?, D52?, D53? | D50?, D52?, D53? |
| Pandemia de COVID-19 y transformaciones posteriores | D54?, D57? | D55? | D54?, D55?, D56? | D54?, D55?, D57? |

## Cifras

Generado por `scripts/coverage_map.py` a partir de la base de datos el 2026-12-02. Cada casilla lista las fuentes con datos en ese periodo. Los territorios y los cortes temporales los hemos elegido a partir de las preguntas y episodios del enunciado.

- `*` faltan años del periodo o algún país del grupo.
- `hueco`: ninguna fuente de la base tiene datos; el sistema debe abstenerse.
- Europa, Asia y Mundo de la ONU siguen la clasificación M49; Zona euro reúne el agregado del Banco Mundial y los de Eurostat, que declaran su composición.
- La deuda federal de FRED no se cuenta: no es la deuda bruta de las administraciones.
- El periodo `2000–hoy` se considera completo si llega a 2024.

### PIB nominal

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |
| EE. UU. | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |
| Alemania, Francia, Italia y Reino Unido | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |
| Zona euro | hueco | hueco | hueco | S01 | S01 | S01 |
| Europa | hueco | hueco | hueco | S05* | S05 | S05 |
| América Latina | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |
| Asia | hueco | hueco | hueco | S05* | S05 | S05 |
| Mundo | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |

### PIB real

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |
| EE. UU. | hueco | S10* | S10 | S01, S05*, S10 | S01, S05, S10 | S01, S05, S10 |
| Alemania, Francia, Italia y Reino Unido | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |
| Zona euro | hueco | hueco | hueco | S01 | S01 | S01 |
| Europa | hueco | hueco | hueco | S05* | S05 | S05 |
| América Latina | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |
| Asia | hueco | hueco | hueco | S05* | S05 | S05 |
| Mundo | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |

### Crecimiento del PIB

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | hueco | hueco | hueco | S01*, S05* | S01, S02, S05 | S01, S02, S05 |
| EE. UU. | hueco | S10* | S10 | S01*, S05*, S10 | S01, S02, S05, S10 | S01, S02, S05, S10 |
| Alemania, Francia, Italia y Reino Unido | hueco | hueco | hueco | S01*, S05* | S01, S02, S05 | S01, S02, S05 |
| Zona euro | hueco | hueco | hueco | S01* | S01, S02* | S01, S02 |
| Europa | hueco | hueco | hueco | S05* | S05 | S05 |
| América Latina | hueco | hueco | hueco | S01*, S05* | S01, S02, S05 | S01, S02, S05 |
| Asia | hueco | hueco | hueco | S05* | S05 | S05 |
| Mundo | hueco | hueco | hueco | S01*, S05* | S01, S02, S05 | S01, S02, S05 |

### PIB por habitante

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S08 | S08 | S08 | S01, S05*, S08 | S01, S05, S07*, S08 | S01, S05, S07, S08* |
| EE. UU. | S08 | S08 | S08 | S01, S05*, S08 | S01, S05, S08 | S01, S05, S08* |
| Alemania, Francia, Italia y Reino Unido | S08 | S08 | S08 | S01, S05*, S07*, S08 | S01, S05, S07*, S08 | S01, S05, S07*, S08* |
| Zona euro | hueco | hueco | hueco | S01 | S01, S07* | S01, S07 |
| Europa | hueco | hueco | hueco | S05* | S05 | S05 |
| América Latina | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |
| Asia | hueco | hueco | hueco | S05* | S05 | S05 |
| Mundo | hueco | hueco | hueco | S01, S05* | S01, S05 | S01, S05 |

### Inflación

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S09* | S09 | S09 | S01, S09 | S01, S02, S07*, S09 | S01, S02, S07, S09* |
| EE. UU. | S09* | S09, S10 | S09, S10 | S01, S09, S10 | S01, S02, S09, S10 | S01, S02, S07*, S09*, S10 |
| Alemania, Francia, Italia y Reino Unido | S09* | S09 | S09 | S01, S09 | S01, S02, S07*, S09 | S01, S02, S07*, S09* |
| Zona euro | hueco | hueco | hueco | S01 | S01, S02*, S07* | S01, S02, S07 |
| Europa | hueco | hueco | hueco | hueco | hueco | hueco |
| América Latina | hueco | hueco | hueco | S01* | S01, S02 | S01, S02 |
| Asia | hueco | hueco | hueco | hueco | hueco | hueco |
| Mundo | hueco | hueco | hueco | hueco | S01*, S02 | S01, S02 |

### Desempleo

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | hueco | S09* | S09 | S01*, S09 | S01, S02, S07*, S09 | S01, S02, S07, S09* |
| EE. UU. | S09 | S09, S10* | S09, S10* | S01, S09, S10 | S01, S02, S09, S10 | S01, S02, S09*, S10 |
| Alemania, Francia, Italia y Reino Unido | S09* | S09* | S09* | S01*, S09 | S01*, S02, S07*, S09 | S01, S02, S07*, S09* |
| Zona euro | hueco | hueco | hueco | hueco | S01*, S02* | S01, S02, S07 |
| Europa | hueco | hueco | hueco | hueco | hueco | hueco |
| América Latina | hueco | hueco | hueco | hueco | S01* | S01 |
| Asia | hueco | hueco | hueco | hueco | hueco | hueco |
| Mundo | hueco | hueco | hueco | hueco | S01* | S01 |

### Deuda pública

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S03, S09 | S03*, S09* | S03, S09 | S03, S09 | S02, S03, S07*, S09 | S02, S03, S07, S09* |
| EE. UU. | S09 | S03*, S09 | S03, S09 | S03, S09 | S03, S09 | S02*, S03, S09* |
| Alemania, Francia, Italia y Reino Unido | S03, S09 | S03*, S09* | S03*, S09* | S03, S09 | S02*, S03, S07*, S09 | S02, S03, S07*, S09* |
| Zona euro | hueco | hueco | hueco | hueco | S02*, S07* | S02, S07 |
| Europa | hueco | hueco | hueco | hueco | hueco | hueco |
| América Latina | hueco | hueco | hueco | hueco | hueco | S02 |
| Asia | hueco | hueco | hueco | hueco | hueco | hueco |
| Mundo | hueco | hueco | hueco | hueco | hueco | hueco |

### Comercio exterior

| Territorio | 1900–1913 | 1914–1945 | 1946–1959 | 1960–1979 | 1980–1999 | 2000–hoy |
|---|---|---|---|---|---|---|
| España | S09 | S09 | S09 | S01*, S09 | S01, S09 | S01, S09* |
| EE. UU. | S09 | S09 | S09 | S01*, S09 | S01, S09 | S01, S09* |
| Alemania, Francia, Italia y Reino Unido | S09 | S09* | S09* | S01*, S09 | S01, S09 | S01, S09* |
| Zona euro | hueco | hueco | hueco | S01* | S01 | S01 |
| Europa | hueco | hueco | hueco | hueco | hueco | hueco |
| América Latina | hueco | hueco | hueco | S01 | S01 | S01 |
| Asia | hueco | hueco | hueco | hueco | hueco | hueco |
| Mundo | hueco | hueco | hueco | S01* | S01 | S01 |
