-- =============================================================================
-- Día 3 · Bloque D · SOLUCIONES · Agregaciones, GROUP BY y HAVING
-- =============================================================================


-- =============================================================================
-- Ej. 11 · KPIs de transacciones por moneda   (6 filas)
-- =============================================================================
SELECT
    moneda,
    COUNT(*)                   AS n_transacciones,
    SUM(monto)                 AS monto_total,
    ROUND(AVG(monto), 2)       AS ticket_promedio,
    MIN(monto)                 AS monto_min,
    MAX(monto)                 AS monto_max,
    COUNT(DISTINCT cuenta_id)  AS cuentas_activas
FROM fintech.transacciones
WHERE estado = 'aprobada'
  AND fecha_hora >= '2026-09-01'
  AND fecha_hora <  '2026-10-01'
GROUP BY moneda
ORDER BY n_transacciones DESC;
-- MXN | 11930 | 52401797.51 | 4392.44 | 20.58 | 552096.98 | 1134 …

-- ❌ Respuesta a la pregunta: NO. Sumar 6,895 millones de COP con 1.4 millones de USD da un
--    número sin significado, dominado por la moneda con más ceros. Para un total, primero
--    se convierte a USD con comun.tipos_cambio (día 4: un JOIN por fecha y moneda).
--    Lo mismo pasa con el ticket promedio "global".
--
-- 💡 Claves
--  • Toda columna del SELECT debe estar en el GROUP BY o dentro de una función de agregación.
--    PostgreSQL te obliga; MySQL lo exige con ONLY_FULL_GROUP_BY (activo por defecto desde
--    5.7). Sin ese modo, MySQL devuelve un valor arbitrario sin avisar.
--  • COUNT(DISTINCT) es la agregación cara: tiene que recordar cada valor visto. En
--    grandes volúmenes se usan aproximaciones (HyperLogLog: APPROX_COUNT_DISTINCT en
--    Snowflake o BigQuery).
--  • AVG sobre numeric devuelve muchos decimales; redondea solo en la PRESENTACIÓN, nunca
--    antes de seguir calculando.
--  • Mediana: PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY monto). Para tickets con valores
--    extremos (máximo de 552 mil MXN contra un promedio de 4 mil) describe mejor el caso
--    típico. MySQL no la tiene nativa.
--
-- 🔀 MySQL: idéntica.


-- =============================================================================
-- Ej. 12 · Ciudades con más clientes   (10 filas)
-- =============================================================================
SELECT codigo_pais, ciudad, COUNT(*) AS clientes_activos
FROM comercial.clientes
WHERE estado = 'activo'            -- filtra FILAS antes de agrupar
GROUP BY codigo_pais, ciudad
HAVING COUNT(*) >= 100             -- filtra GRUPOS después de agrupar
ORDER BY clientes_activos DESC;

-- 💡 WHERE contra HAVING
--  • WHERE se aplica antes de agrupar y no puede usar agregados.
--    HAVING se aplica después y sí puede.
--  • ⚡ Si una condición no depende de un agregado, ponla en WHERE. Agrupar menos filas
--    es más barato. Por ejemplo, `HAVING codigo_pais = 'MX'` funciona en PostgreSQL,
--    pero es mala práctica (el optimizador suele moverla a WHERE, pero no cuentes con eso).
--  • En PostgreSQL no se puede escribir HAVING clientes_activos >= 100, porque el alias aún
--    no existe cuando se evalúa HAVING. MySQL sí lo permite, como extensión no estándar.
--
-- 💡 Respuesta a la pregunta extra: el nombre de una ciudad no es una clave. Puede haber
--    "San José" en Costa Rica y en otro país. Agrupar solo por ciudad los fusionaría en
--    silencio. Agrupa por la clave natural completa (país + ciudad).
--
-- 🔀 MySQL: idéntica.
