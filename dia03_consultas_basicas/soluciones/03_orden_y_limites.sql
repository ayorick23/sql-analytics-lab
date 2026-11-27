-- =============================================================================
-- Día 3 · Bloque C · SOLUCIONES · ORDER BY, LIMIT y empates
-- =============================================================================


-- =============================================================================
-- Ej. 08 · Reporte de bajas de Costa Rica   (15 filas, todas churn)
-- =============================================================================
SELECT cliente_id, nombre_comercial, estado, fecha_registro, fecha_baja
FROM comercial.clientes
WHERE codigo_pais = 'CR'
ORDER BY fecha_baja DESC NULLS LAST,
         fecha_registro,
         cliente_id
LIMIT 15;
-- Fila 1: 3237 | Tienda López | churn | 2026-03-29 … | 2026-09-29
-- Fila 2: 3906 | Tienda Online Reyes | churn | 2026-07-29 … | 2026-09-29  ← mismo fecha_baja;
--         desempata fecha_registro.

-- ❌ La trampa: ORDER BY fecha_baja DESC (sin NULLS LAST)
--    En PostgreSQL el NULL se trata como el valor MÁS GRANDE: va al final en ASC y
--    AL INICIO en DESC. Los 15 primeros serían clientes activos (fecha_baja nula).
--
-- 🔀 MySQL: en MySQL el NULL es el MÁS PEQUEÑO (al revés). ORDER BY fecha_baja DESC ya los
--    deja al final y la consulta "ingenua" funciona por casualidad. No existe NULLS LAST;
--    para controlarlo explícitamente se escribe:
--        ORDER BY fecha_baja IS NULL, fecha_baja DESC, fecha_registro, cliente_id
--    (FALSE = 0 va antes que TRUE = 1). Este truco también funciona en PostgreSQL.
--    👉 Moraleja: la misma consulta da resultados distintos según el motor. Sé explícito.
--
-- 💡 ¿Por qué tres claves de orden? Con LIMIT, si el orden no es TOTAL (único), las filas
--    que quedan en el corte pueden cambiar entre ejecuciones. cliente_id (la PK) garantiza
--    un orden determinista.


-- =============================================================================
-- Ej. 09 · Ejecutivos con las cuotas más altas   (14 filas)
-- =============================================================================
SELECT ejecutivo_id, cuota_nuevo_mrr_usd
FROM comercial.cuotas_ventas
WHERE mes = '2026-09-01'
ORDER BY cuota_nuevo_mrr_usd DESC
FETCH FIRST 10 ROWS WITH TIES;

-- ❌ Con LIMIT 10 salen 10 filas: los 8 de 200.00 y DOS de los seis de 150.00,
--    elegidos arbitrariamente. Cuatro ejecutivos con la misma cuota quedarían fuera.
--
-- 💡 WITH TIES
--  • Devuelve las N primeras filas MÁS las que empatan con la última según el ORDER BY.
--  • Requiere ORDER BY, y es estándar SQL:2008 (PostgreSQL 13+, SQL Server con TOP … WITH
--    TIES, Oracle 12c+).
--  • FETCH FIRST n ROWS ONLY es la forma estándar de LIMIT n.
--  • Pregunta de entrevista: "Top 3 productos por ventas, ¿qué haces con los empates?".
--    Respuestas: WITH TIES, o RANK()/DENSE_RANK() con una ventana (día 6). DENSE_RANK
--    responde otra pregunta: "los 3 NIVELES de cuota más altos" (aquí, 29 filas).
--
-- 🔀 MySQL: no existe WITH TIES. En MySQL 8 se resuelve con una ventana:
--      SELECT ejecutivo_id, cuota_nuevo_mrr_usd FROM (
--          SELECT ejecutivo_id, cuota_nuevo_mrr_usd,
--                 RANK() OVER (ORDER BY cuota_nuevo_mrr_usd DESC) AS rk
--          FROM cuotas_ventas WHERE mes = '2026-09-01') t
--      WHERE rk <= 10;


-- =============================================================================
-- Ej. 10 · Directorio paginado (página 3)   (20 filas)
-- =============================================================================
SELECT empleado_id, apellido, nombre, puesto
FROM rrhh.empleados
WHERE fecha_salida IS NULL
ORDER BY apellido, nombre, empleado_id
LIMIT 20 OFFSET 40;          -- página p (desde 1) → OFFSET (p − 1) × 20

-- 💡 Respuesta a la pregunta extra: sin `empleado_id` como desempate, dos "Juan Pérez"
--    podrían intercambiar su posición entre la consulta de la página 2 y la de la página 3.
--    Uno aparecería dos veces y el otro nunca. Pagina siempre por un orden ÚNICO.
--
-- ⚡ Rendimiento: OFFSET no "salta" filas gratis. Para la página 1000, el motor ordena y
--    DESCARTA 19,980 filas. Para APIs o tablas grandes se usa *keyset pagination*
--    (o "seek method"): recuerdas la última fila vista y pides las siguientes. La última fila
--    de la página 2 es 38 | Contreras Ramos | Gustavo; así se pide la página 3:
--      SELECT … WHERE fecha_salida IS NULL
--        AND (apellido, nombre, empleado_id) > ('Contreras Ramos', 'Gustavo', 38)
--      ORDER BY apellido, nombre, empleado_id LIMIT 20;
--    Con un índice sobre (apellido, nombre, empleado_id), cuesta lo mismo en la página 1 que
--    en la 1000. La comparación de tuplas (a, b, c) > (x, y, z) también funciona en MySQL 8.
--
-- 🔀 MySQL: LIMIT 20 OFFSET 40 funciona igual. La forma antigua es LIMIT 40, 20
--    (offset primero). Es fácil confundirla, así que evítala.
