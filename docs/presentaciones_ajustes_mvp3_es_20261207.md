# Ajustes puntuales de la presentación Agrologistic MVP3.0

La base de trabajo es la presentación en español del 4 de diciembre de 2026.
Conservar la pregunta de investigación, los mapas históricos y el diseño
de la presentación. Integrar la evidencia de escala en el bloque de
resultados y usar las notas del presentador para los límites de interpretación.

## Resultado de la extensión cronológica

**Tres poblaciones alcanzan el criterio P0 con K fijo en 4**

Las soluciones STO para h300, h400 y h500 cubrieron toda la demanda interna
en los nueve escenarios de cada caso. Los cuatro componentes del criterio
P0 quedaron dentro de sus tolerancias. El costo económico observado pasó
de 384,086 a 373,895 mil millones de reales entre h300 y h500. El transporte
explica la mayor parte de la diferencia.

| Población | Candidatos instalados | Costo, miles de millones de BRL | Gap final |
| --- | ---: | ---: | ---: |
| h300 | 138 | 384,086 | 0,004355 % |
| h400 | 206 | 379,685 | 0,003973 % |
| h500 | 251 | 373,895 | 0,001710 % |

Nota para la exposición. K=4 se fijó para comparar las tres poblaciones.
Las comparaciones entre DET y STO, los pisos β y los límites α tienen
cobertura cronológica en h215. Los tiempos y la memoria de h215 se
midieron en Intel. La serie h300–h500 usó AMD y un límite de memoria
distinto. Las comparaciones entre plataformas son descriptivas.

## Cómo leer la frontera observada en h215

**Las decisiones comparan costo, servicio y penalizaciones de capacidad**

Primero, identificar las soluciones que cumplen la política comparada.
Después, observar si la mejora en una dimensión se mantiene sin empeorar
las demás al considerar los intervalos de reconstrucción. Si los intervalos
se solapan, la comparación queda abierta. Los puntos corresponden al
conjunto de planes evaluados.

Nota para la exposición. Los perfiles P5–P8 usan ocho certificados
de reutilización de soluciones. La frontera describe los planes observados
por modo y por política. El intervalo de gap del objetivo escalar tiene
una interpretación distinta de los intervalos de reconstrucción.

## Fuentes

- [Síntesis de escala](evidence/mvp3_sto_scale_synthesis_20261207.json)
- [Síntesis h215 A1–A5](evidence/mvp3_a1_a5_20261203/synthesis_PTBR.md)
- [Presentación base](presentations/20261204_S3R_ES_20261214/README.md)
