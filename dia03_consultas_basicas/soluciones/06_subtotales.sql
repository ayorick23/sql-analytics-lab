-- =============================================================================
-- Día 3 · Bloque F · SOLUCIONES · ROLLUP, CUBE y GROUPING SETS
-- =============================================================================


-- =============================================================================
-- Ej. 15 · Headcount con subtotales   (25 filas)
-- =============================================================================
SELECT
    CASE WHEN GROUPING(codigo_pais) = 1 THEN 'TOTAL' ELSE codigo_pais END AS pais,
    CASE
        WHEN GROUPING(codigo_pais) = 1 THEN ''
        WHEN GROUPING(modalidad)   = 1 THEN 'Subtotal'
        ELSE modalidad
    END                                                                  AS modalidad,
    COUNT(*)                                                             AS headcount
FROM rrhh.empleados
WHERE fecha_salida IS NULL
GROUP BY ROLLUP (codigo_pais, modalidad)
ORDER BY GROUPING(codigo_pais), codigo_pais, GROUPING(modalidad), modalidad;
-- CO hibrido 19 · CO presencial 10 · CO remoto 8 · CO Subtotal 37 · … · TOTAL 261

-- 💡 Cómo funciona
--  • ROLLUP (a, b) = GROUPING SETS ((a, b), (a), ()): detalle, subtotal por `a` y total.
--    Es jerárquico: el orden de las columnas importa.
--  • CUBE (a, b) = GROUPING SETS ((a, b), (a), (b), ()): TODAS las combinaciones. Aquí
--    agregaría subtotales por modalidad de todos los países (3 filas más).
--  • En las filas de subtotal, la columna "colapsada" vale NULL. GROUPING(col) devuelve 1
--    en ese caso, y así distingue un NULL de subtotal de un NULL real de los datos.
--    Por eso es mejor que COALESCE(codigo_pais, 'TOTAL'): si hubiera empleados con país
--    nulo, COALESCE los confundiría con el total.
--  • Ordenar por GROUPING() coloca subtotales y totales donde quieres, sin depender de
--    dónde caen los NULL.
--  • ⚡ Una sola lectura de la tabla. La alternativa con 3 consultas y UNION ALL recorre la
--    tabla 3 veces.
--
-- 🧠 ¿Cuándo usarlo? En reportes y exportaciones a Excel. En un modelo de datos (dbt) NO
--    se guardan filas de subtotal en la tabla: cualquiera que haga SUM(headcount)
--    contaría doble. Los totales los calcula la herramienta de BI.
--
-- 🔀 MySQL: solo tiene la sintaxis WITH ROLLUP (no hay CUBE ni GROUPING SETS):
--      SELECT IF(GROUPING(codigo_pais), 'TOTAL', codigo_pais) AS pais,
--             IF(GROUPING(codigo_pais), '', IF(GROUPING(modalidad), 'Subtotal', modalidad)) AS modalidad,
--             COUNT(*) AS headcount
--      FROM empleados WHERE fecha_salida IS NULL
--      GROUP BY codigo_pais, modalidad WITH ROLLUP;
--    (GROUPING() existe en MySQL desde la versión 8.0.)


-- =============================================================================
-- Ej. 16 · MRR vigente por plan   (TOTAL | 3111 | 3111 | 175018.50)
-- =============================================================================
SELECT
    CASE WHEN GROUPING(plan_id) = 1 THEN 'TOTAL' ELSE plan_id::text END AS plan,
    COUNT(*)                     AS suscripciones,
    COUNT(DISTINCT cliente_id)   AS clientes,
    SUM(precio_mensual_usd)      AS mrr_usd
FROM comercial.suscripciones
WHERE fecha_inicio <= comun.fecha_corte()
  AND (fecha_fin IS NULL OR fecha_fin > comun.fecha_corte())
GROUP BY GROUPING SETS ((plan_id), ())
ORDER BY GROUPING(plan_id), plan_id;
-- 1 | 1207 | 1207 |  25984.00
-- 2 | 1311 | 1311 |  63903.35
-- 3 |  593 |  593 |  85131.15
-- TOTAL | 3111 | 3111 | 175018.50

-- ❌ Trampa 1, fecha_fin exclusiva (175,138.50):
--      … AND (fecha_fin IS NULL OR fecha_fin >= comun.fecha_corte())
--    Si fecha_fin = 2026-09-30, la suscripción terminó al INICIO del 30 y ya no está
--    vigente ese día. Con >= cuentas 120 USD de suscripciones que ya terminaron. Una
--    suscripción está vigente en el día d si  fecha_inicio <= d < fecha_fin.
--
-- ❌ Trampa 2, olvidar los NULL (resultado NULL, 0 filas):
--      … AND fecha_fin > comun.fecha_corte()
--    Las vigentes tienen fecha_fin NULL, y NULL > fecha da NULL, así que no pasa ninguna.
--    Alternativa compacta: COALESCE(fecha_fin, 'infinity') > comun.fecha_corte().
--
-- 💡 Respuesta a la pregunta extra: suscripciones = clientes porque cada cliente tiene
--    COMO MÁXIMO una suscripción vigente en cada fecha. Un upgrade o un downgrade cierra la
--    fila anterior y abre una nueva. Ese es el contrato de una tabla SCD2 ("una fila vigente
--    por entidad"). Esta consulta sirve como TEST de calidad: si alguna vez
--    COUNT(*) > COUNT(DISTINCT cliente_id), hay solapamientos. En dbt se escribe como test.
--    Además, 3111 coincide con los clientes en estado 'activo' (validación cruzada).
--
-- 💡 GROUPING SETS ((plan_id), ()) es "agrupa por plan y además dame el total". Es lo
--    mismo que ROLLUP(plan_id) con una sola columna. COUNT(DISTINCT) en la fila TOTAL se
--    recalcula sobre todas las filas, no se suman los parciales. Eso importa cuando un
--    cliente puede aparecer en varios grupos.
--
-- 🔀 MySQL:
--      SELECT IF(GROUPING(plan_id), 'TOTAL', plan_id) AS plan, COUNT(*) AS suscripciones,
--             COUNT(DISTINCT cliente_id) AS clientes, SUM(precio_mensual_usd) AS mrr_usd
--      FROM suscripciones
--      WHERE fecha_inicio <= '2026-09-30'
--        AND (fecha_fin IS NULL OR fecha_fin > '2026-09-30')
--      GROUP BY plan_id WITH ROLLUP;
