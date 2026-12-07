# Guion de la presentación final (5 minutos)

Diapositivas: `slides_final.pdf` (5 + respaldo). Dashboard:
https://shonyalv.github.io/DV---Employment-quality-vs-cost-of-living-in-Ecuador/

Antes de empezar: abrir el dashboard en otra pestaña, tema claro, período "All", grupo "National".

| Bloque | Tiempo | Acumulado |
|---|---|---|
| 1. Problema y datos | 0:45 | 0:45 |
| 2. Munzner y requisitos | 0:45 | 1:30 |
| 3. Dashboard | 0:30 | 2:00 |
| Demo en vivo | 1:30 | 3:30 |
| 4. Hallazgos y evidencia | 0:50 | 4:20 |
| 5. Límites y cierre | 0:35 | 4:55 |

---

## Diapositiva 1 — ¿Alcanza el sueldo para vivir? (0:45)

> En Ecuador, el salario básico no alcanza para la canasta básica. En septiembre de 2020 faltaban 311 dólares al mes. En abril de 2026 faltan 347. La brecha en dólares creció 36 dólares, y llegó a 353 en octubre de 2025. Es justo decir que el salario cubre un poco más en proporción: pasó de 56 a 58 por ciento. Pero la distancia en dólares es mayor.
>
> Mi pregunta es: ¿cómo ha cambiado la calidad del empleo desde 2020, y cuánto de la canasta cubre el ingreso real, por sexo, área y ciudad? Uso solo datos abiertos del INEC, de septiembre de 2020 a abril de 2026, para no mezclar la canasta antigua con la nueva de julio de 2026.

**Transición:** "Para responder eso, seguí el modelo anidado de Munzner."

## Diapositiva 2 — Del problema a los requisitos (0:45)

> Cada nivel del modelo cambió una decisión. Como la canasta es por hogar, comparo el ingreso laboral del hogar, no el salario de una persona. Como la encuesta mensual no representa ciudades, la vista de ciudades es trimestral. Como no hay datos por debajo de urbano y rural, no hice un mapa. Y validé mis cálculos: los microdatos reproducen las tasas del INEC con menos de 0,05 puntos de diferencia en 216 de 228 comparaciones.
>
> A la derecha están los cinco requisitos. Cada uno tiene una vista o interacción y una tarea de prueba.

**Transición:** "Así se ve el resultado."

## Diapositiva 3 — El dashboard (0:30, luego demo)

> Son cuatro vistas coordinadas en D3. A muestra la composición del empleo como área apilada al 100 por ciento. B compara canasta y salario con el eje desde cero, para que la brecha se lea como distancia. C ordena las ciudades y marca la línea de 1: a la izquierda, el ingreso no cubre la canasta. D detalla el gasto de la ciudad elegida. Mejor se los muestro.

**Transición:** cambiar a la pestaña del navegador.

## Demo en vivo, clic a clic (1:30)

| # | Acción | Qué digo |
|---|---|---|
| 1 | Clic en el chip **Women** (arriba). Luego **Rural**. | "Los botones de grupo están arriba. Cambian la vista A. Para mujeres, el empleo adecuado es menor; en lo rural, mucho menor." |
| 2 | Arrastrar el **brush** sobre 2024 en la vista A (o botón de período **2024**). | "Ahora selecciono 2024 en A. Esto no solo resalta: B, C y D se recalculan con los datos de ese año." |
| 3 | Señalar la vista **C**. | "En 2024, Guayaquil es la ciudad más baja: el ingreso mediano del hogar cubre 0,82 de su canasta." |
| 4 | Clic (o Tab + Enter) en **Guayaquil** en C. | "Al elegir Guayaquil, D muestra su canasta por grupo. El más caro es Misceláneos, unos 297 dólares al mes." |
| 5 | Botón de período **2021**. Señalar la **banda sombreada** en A y la **nota** bajo el título de C. | "La banda marca enero a mayo de 2021, que el INEC recalculó. Y la nota de C avisa que en 2021 solo hay dos trimestres; no relleno los que faltan." |
| 6 | Volver a **All**. | "Todo esto funciona también con teclado." |

**Plan B (si la página no carga):** ir a la diapositiva "Respaldo: secuencia de la demo" (página 7) y narrar los mismos pasos sobre las capturas 1 → 2 → 3 (período completo, 2021, 2024 + Guayaquil). Las capturas muestran el grupo *Urban*, no *Women/Rural*: decirlo.

**Transición:** volver a las diapositivas. "¿Qué nos dicen los datos?"

## Diapositiva 4 — Lo que muestran los datos (0:50)

> Tres hallazgos. Primero, la brecha entre canasta y salario básico subió 36 dólares en el período. Segundo, en Guayaquil y Machala el ingreso laboral mediano del hogar no cubre la canasta: en el último trimestre de 2025, 0,80 y 0,82. En 62 de 90 combinaciones de ciudad y trimestre, el ingreso queda por debajo. Tercero, la brecha de empleo adecuado entre lo urbano y lo rural, 25 puntos, es más del doble que entre hombres y mujeres, 12 puntos.
>
> ¿Cómo sé que el dashboard permite ver esto? Cinco tareas se resuelven en el dashboard con pruebas automáticas, y pasan. La respuesta mide unos 15 milisegundos al mover el brush. Las sesiones con personas están planificadas, pero aún no las hice.

**Transición:** "Esto tiene límites claros."

## Diapositiva 5 — Límites y cierre (0:35)

> No muestro intervalos de confianza. Faltan algunos trimestres y un mes de canasta. La canasta del INEC es para un hogar de cuatro personas con 1,60 perceptores. Y uso dólares nominales.
>
> Mi conclusión: un salario básico no alcanza para la canasta, y la brecha en dólares sigue creciendo. El dashboard está en este código QR. Gracias. ¿Preguntas?

---

## Conteo de palabras y tiempo estimado

Conteo del texto hablado (citas `>` y columna "Qué digo" de la demo), hecho con un script sobre este archivo:
A ~130 palabras/min. Las pausas de la demo (clics, transiciones)
añaden unos 30–40 s.

**Resultado:** 580 palabras habladas (463 en diapositivas + 117 en la demo) ≈ 4:28 a 130 palabras/min; con pausas de la demo, ≈ 5:00.

---

## Cifras y fuentes (filas = número de línea del archivo, encabezado = línea 1)

| Cifra | Valor | Archivo y fila |
|---|---|---|
| Brecha sep 2020 | 711,03 − 400 = US$311,03 | `data/processed/basket_vs_sbu_monthly.csv`, línea 2 (`basket_usd`, `sbu_usd`) |
| Brecha abr 2026 | 828,97 − 482 = US$346,97 | idem, línea 69 |
| Aumento | +US$35,94 (≈ +36) | líneas 2 y 69 |
| Brecha máxima | US$353,22, oct 2025 | idem, línea 63 (máximo de `basket_usd − sbu_usd`, 68 meses) |
| SBU/canasta | 56,26 % → 58,14 % | idem, `sbu_to_basket`, líneas 2 y 69 |
| Ingreso familiar INEC / canasta, sep 2020 | 746,67 / 711,03 = 105 % | idem, `inec_family_income_usd`, línea 2 (solo para preguntas) |
| Canasta para hogar de 4 con 1,60 perceptores | — | `docs/data_notes.md`, líneas 48 y 102 |
| Ingreso del hogar / canasta, 2025-Q4 | Ambato 1,00; Cuenca 1,04; Guayaquil 0,80; Machala 0,82; Quito 0,92 | `data/processed/city_income_quarterly.csv`, líneas 87–91 (`income_to_basket`) |
| Ciudad-trimestres < 1 | 62 de 90 (68,9 %) | idem, todas las filas |
| Hogares que cubren la canasta, Guayaquil 2025-Q4 | 40,5 % | idem, línea 89 (`households_covering_basket_pct`) (solo para preguntas) |
| Tamaño de muestra mínimo por ciudad-trimestre | 1 416 hogares (Ambato, 2021-Q3); ninguna fila marcada `low_sample` | idem, `households_n`, `low_sample` |
| Empleo adecuado nacional | 30,8 % (sep 2020) → 34,3 % (abr 2026) | `data/processed/employment_rates_monthly.csv`, líneas 16 y 4706 (vía `docs/evaluation/expected_answers.csv`, T1) |
| Brechas abr 2026 | urbano 42,7 − rural 17,5 = 25,2 pp; hombres 39,3 − mujeres 27,5 = 11,8 pp | idem, líneas 4734, 4720, 4692, 4748 (T2) |
| Guayaquil 2024 | 0,82, la más baja (Machala 0,83) | `city_income_quarterly.csv`, líneas 54, 59, 64, 69 (T4a) |
| Misceláneos Guayaquil 2024 | US$297/mes (Alimentos US$257) | `data/processed/basket_by_city_monthly.csv`, líneas 990…1265 (T4b) |
| 2021: trimestres en C | 2 (2021-Q3, 2021-Q4) | `city_income_quarterly.csv`, líneas 2–11 (T5a) |
| Banda sombreada | ene–may 2021, recalculado por INEC | `employment_rates_monthly.csv`, `inec_recalculated` (T5c) |
| Validación de microdatos | 216 de 228 comparaciones dentro de ±0,05 pp; las 12 de 2021-Q1 difieren hasta 1,96 pp | `docs/data_notes.md`, líneas 92–96; `data/processed/qa/enemdu_validation_quarterly.csv` |
| Trimestres faltantes | 2020-Q4, 2021-Q1, 2021-Q2, 2026-Q1; canasta: mayo 2023 | `docs/data_notes.md`, líneas 97–101 |
| Tests T1–T5 | 5 pasan (ejecutados el 2026-12-07) | `tests/web/test_evaluation_tasks.py` |
| Latencia (sitio publicado) | mediana 15,2 ms por movimiento del brush; 16,2 ms por chip | `docs/evaluation/latency.md`, tabla "Results" |

---

## Preguntas probables

1. **"Si la proporción SBU/canasta mejoró, ¿por qué dices que la brecha crece?"**
   Las dos cosas son ciertas. En proporción, el salario cubre un poco más: de 56 a 58 %. Pero en dólares faltan 36 más al mes, porque la canasta subió más dólares que el salario; y eso es lo que una familia tiene que completar.

2. **"La canasta es para un hogar con 1,60 perceptores, no para un salario."**
   Correcto, por eso B es solo una referencia. Con 1,60 perceptores, el ingreso familiar que calcula el INEC cubría 105 % de la canasta en sep 2020. Por eso la vista C usa el ingreso laboral real de cada hogar, aunque ese hogar no sea igual al hogar tipo.

3. **"¿Dólares nominales o reales?"**
   Nominales. La canasta ya es un precio, así que la razón ingreso/canasta no depende de deflactar. Pero la brecha en dólares sí es nominal, y lo digo como límite.

4. **"¿Por qué no un mapa?"**
   La encuesta solo es representativa a nivel nacional, urbano y rural, y trabajo con cinco ciudades que tienen canasta propia. Un mapa con cinco puntos lejanos codificaría geografía, no la razón. Las barras ordenadas comparan mejor.

5. **"¿Por qué área apilada?"**
   La tarea es ver la composición: qué parte de la fuerza laboral tiene empleo adecuado, subempleo, etc. Al 100 % las partes suman el total y se ve cómo cambia la mezcla mes a mes. Para valores exactos hay tooltip y tabla.

6. **"¿Hicieron pruebas con usuarios?"**
   Todavía no. Tengo el protocolo, las tareas y los formularios listos. Lo que sí está hecho: las cinco tareas se resuelven en el dashboard con pruebas automáticas, y medí la latencia.

7. **"¿Qué tan confiables son las medianas por ciudad?"**
   Cada ciudad-trimestre tiene al menos 1 416 hogares, y ninguno queda marcado como muestra baja. Son medianas ponderadas con el factor de expansión. Pero no calculé intervalos de confianza: es un límite.

8. **"¿Por qué D3?"**
   Necesitaba vistas coordinadas a medida: un brush que recalcula otras tres vistas, teclado y tablas. D3 da ese control sin un framework, y corre en GitHub Pages sin compilar nada.
