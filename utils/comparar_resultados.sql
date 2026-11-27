-- =============================================================================
-- Plantilla: ¿mi consulta devuelve EXACTAMENTE lo mismo que la solución?
-- =============================================================================
-- 1. Pega tu consulta en el CTE `mia` y la solución en `solucion`
--    (sin el ORDER BY final y sin punto y coma).
-- 2. Ambas deben devolver las mismas columnas, en el mismo orden y con tipos compatibles.
-- 3. Ejecuta. Si todo está bien verás: conteos iguales y 0 filas de diferencia.
--
-- ¿Por qué EXCEPT ALL y no EXCEPT?
--   EXCEPT elimina duplicados: si tu consulta repite una fila (típico fan-out de un JOIN)
--   EXCEPT no lo detectaría. EXCEPT ALL respeta la multiplicidad.
--
-- Ojo con decimales: si redondeas distinto (ROUND 2 vs sin redondear), las filas no
-- coincidirán. Redondea igual en ambas o compara con ROUND(x, 2).
-- =============================================================================

WITH mia AS (
    -- ▼ TU CONSULTA AQUÍ
    SELECT codigo_pais, count(*) AS clientes
    FROM comercial.clientes
    GROUP BY codigo_pais
),
solucion AS (
    -- ▼ CONSULTA DE LA SOLUCIÓN AQUÍ
    SELECT c.codigo_pais, count(*) AS clientes
    FROM comercial.clientes AS c
    GROUP BY 1
),
solo_en_mia AS (
    SELECT * FROM mia
    EXCEPT ALL
    SELECT * FROM solucion
),
solo_en_solucion AS (
    SELECT * FROM solucion
    EXCEPT ALL
    SELECT * FROM mia
)
SELECT 'RESUMEN' AS tipo,
       (SELECT count(*) FROM mia)              AS filas_mia,
       (SELECT count(*) FROM solucion)         AS filas_solucion,
       (SELECT count(*) FROM solo_en_mia)      AS solo_en_mia,
       (SELECT count(*) FROM solo_en_solucion) AS solo_en_solucion,
       CASE WHEN NOT EXISTS (SELECT 1 FROM solo_en_mia)
             AND NOT EXISTS (SELECT 1 FROM solo_en_solucion)
            THEN '✅ IDÉNTICOS' ELSE '❌ DIFERENTES' END AS veredicto;

-- Para VER las diferencias, ejecuta por separado:
-- SELECT 'solo_en_mia' AS origen, * FROM solo_en_mia
-- UNION ALL
-- SELECT 'solo_en_solucion', * FROM solo_en_solucion;
-- (reemplazando el SELECT final de arriba; los CTE se mantienen)
