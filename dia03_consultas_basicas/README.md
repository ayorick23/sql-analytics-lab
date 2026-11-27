# Día 3 · Consultas básicas

> **Escenario.** Es tu primera semana como Analytics Engineer en PagaYa. Antes de tocar dbt, tu líder quiere
> comprobar que dominas las consultas sobre **una sola tabla**: filtrar bien, entender los `NULL`, ordenar y
> paginar sin ambigüedad, y agregar sin mezclar peras con manzanas. Los JOINs llegan el día 4.

## 🎯 Qué vas a practicar

| Bloque | Archivo | Temas |
|---|---|---|
| A | `01_select_where.sql` | `SELECT`, alias, expresiones, `DISTINCT`, `WHERE`, `IN`, rangos de fechas semiabiertos, precedencia `AND`/`OR`, `LIKE`/`ILIKE` con datos sucios |
| B | `02_nulls.sql` | `IS NULL`, `COUNT(*)` contra `COUNT(col)`, `COALESCE`, la trampa de `<>` con `NULL`, `IS DISTINCT FROM` |
| C | `03_orden_y_limites.sql` | `ORDER BY` con varias claves, `NULLS FIRST/LAST`, `LIMIT`/`OFFSET`, desempates deterministas, `FETCH FIRST … WITH TIES` |
| D | `04_agregaciones.sql` | `COUNT`, `COUNT(DISTINCT)`, `SUM`, `AVG`, `MIN`/`MAX`, `GROUP BY`, `HAVING` contra `WHERE` |
| E | `05_agregacion_condicional.sql` | `FILTER (WHERE …)`, `SUM(CASE …)`, tasas y división entera, pivot condicional |
| F | `06_subtotales.sql` | `ROLLUP`, `CUBE`, `GROUPING SETS`, `GROUPING()`; reto de MRR |

16 ejercicios en total: ⭐ básico · ⭐⭐ intermedio · ⭐⭐⭐ de entrevista.

| # | Ejercicio | Nivel | Tablas |
|---|---|---|---|
| 01 | Catálogo de países | ⭐ | `comun.paises` |
| 02 | Combinaciones de tipo y método de pago | ⭐ | `fintech.transacciones` |
| 03 | Altas de clientes de septiembre | ⭐⭐ | `comercial.clientes` |
| 04 | Rechazos por falta de fondos en Guatemala | ⭐⭐ | `fintech.transacciones` |
| 05 | ¿Cuántos contactos usan Gmail? | ⭐⭐ | `raw.crm_contactos_export` |
| 06 | Auditoría de completitud de clientes | ⭐ | `comercial.clientes` |
| 07 | Clientes que no son de retail | ⭐⭐ | `comercial.clientes` |
| 08 | Reporte de bajas de Costa Rica | ⭐⭐ | `comercial.clientes` |
| 09 | Ejecutivos con las cuotas más altas | ⭐⭐ | `comercial.cuotas_ventas` |
| 10 | Directorio paginado | ⭐ | `rrhh.empleados` |
| 11 | KPIs de transacciones por moneda | ⭐⭐ | `fintech.transacciones` |
| 12 | Ciudades con más clientes | ⭐ | `comercial.clientes` |
| 13 | Tasa de rechazo por método de pago | ⭐⭐ | `fintech.transacciones` |
| 14 | Estado de la cartera de facturas (pivot) | ⭐⭐ | `finanzas.facturas` |
| 15 | Headcount con subtotales | ⭐⭐ | `rrhh.empleados` |
| 16 | MRR vigente por plan ⭐ reto | ⭐⭐⭐ | `comercial.suscripciones` |

## 🧭 Cómo trabajar

1. Abre el archivo del bloque en `ejercicios/`, lee el enunciado y escribe tu consulta debajo.
2. Revisa el **resultado esperado** que trae cada enunciado (número de filas o una cifra de control).
   Si coincide, vas bien.
3. Para comparar fila por fila, pega tu consulta y la de `soluciones/` en
   [`utils/comparar_resultados.sql`](../utils/comparar_resultados.sql).
   - `EXCEPT ALL` compara **conjuntos**, no el orden. En los ejercicios de orden (08–10) el orden sí importa:
     compáralo a ojo o agrega `ROW_NUMBER()` como columna. Esto lo veremos el día 6.
4. Lee la solución **aunque hayas acertado**. Explica por qué una forma es mejor que otra, qué trampa
   tienen los datos y cómo se escribe en MySQL, que es el motor del curso.

## 📏 Reglas de la casa

- "Hoy" es `comun.fecha_corte()` (2026-09-30), nunca `CURRENT_DATE`.
- Los timestamps (`timestamptz`) están en **UTC** y la sesión de `pagaya` también. "Septiembre" significa
  septiembre en UTC, salvo que el enunciado diga otra cosa (la hora local se trabaja el día 5).
- Nunca sumes montos de monedas distintas. Si no puedes convertirlos (eso es día 4), agrupa por moneda.
- Usa `SELECT *` solo para explorar. En las soluciones, nombra siempre las columnas.

## 🧠 Conceptos clave del día

**Orden lógico de ejecución**: explica por qué no puedes usar en `WHERE` un alias definido en `SELECT`,
pero sí en `ORDER BY`.

```
FROM → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY → LIMIT/OFFSET
```

**Lógica de tres valores**: `NULL = NULL` no es `TRUE`, es `NULL` (desconocido). `WHERE` solo deja pasar
las filas donde la condición es `TRUE`, así que `x <> 'a'` descarta en silencio las filas con `x` nulo.

**Rangos semiabiertos** `[inicio, fin)`: `col >= '2026-09-01' AND col < '2026-10-01'` funciona igual para
`date` y para `timestamp`, no pierde el último día y permite usar índices. Esto último se explota el día 10.

## 🔀 MySQL contra PostgreSQL en este día

| Concepto | PostgreSQL | MySQL 8 |
|---|---|---|
| Comparar sin distinguir mayúsculas | `ILIKE`, o `LOWER(x) LIKE …` | `LIKE` ya ignora mayúsculas con la *collation* por defecto (`utf8mb4_0900_ai_ci`) |
| Agregación condicional | `COUNT(*) FILTER (WHERE …)` | `SUM(CASE WHEN … THEN 1 ELSE 0 END)` o `SUM(condición)` |
| Top N con empates | `FETCH FIRST n ROWS WITH TIES` | No existe; se usa `RANK()` (día 6) |
| Orden de los `NULL` | Los `NULL` son "los más grandes": van al final en `ASC` y al inicio en `DESC` | Al revés: son "los más pequeños". No hay `NULLS LAST`; se usa `ORDER BY col IS NULL, col` |
| Subtotales | `ROLLUP(a, b)`, `CUBE`, `GROUPING SETS` | Solo `GROUP BY a, b WITH ROLLUP` |
| División `int / int` | Entera: `7/2 = 3` | Decimal: `7/2 = 3.5000` |
| `NULL`-safe equal | `a IS NOT DISTINCT FROM b` | `a <=> b` |
