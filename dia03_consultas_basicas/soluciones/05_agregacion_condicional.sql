-- =============================================================================
-- Día 3 · Bloque E · SOLUCIONES · Agregación condicional y pivot
-- =============================================================================


-- =============================================================================
-- Ej. 13 · Tasa de rechazo por método de pago   (5 filas)
-- =============================================================================
SELECT
    metodo,
    COUNT(*)                                       AS total,
    COUNT(*) FILTER (WHERE estado = 'rechazada')   AS rechazadas,
    ROUND(100.0 * COUNT(*) FILTER (WHERE estado = 'rechazada') / COUNT(*), 2)
                                                   AS tasa_rechazo_pct
FROM fintech.transacciones
GROUP BY metodo
ORDER BY tasa_rechazo_pct DESC;
-- tarjeta_credito 5.67 · tarjeta_debito 5.61 · qr 5.54 · transferencia 3.07 · atm 3.03

-- ❌ Trampa 1, la división entera (todo sale 0):
--      COUNT(*) FILTER (WHERE estado = 'rechazada') / COUNT(*)
--    bigint / bigint en PostgreSQL es división ENTERA: 7632 / 134716 = 0.
--    Basta con que un operando sea decimal: 100.0 * …  o  …::numeric.
--    Multiplica ANTES de dividir.
--
-- ⚠️ Trampa 2, el denominador: si filtras con WHERE estado = 'rechazada', pierdes el total.
--    Por eso la condición va DENTRO del agregado y no en el WHERE.
--
-- 💡 Formas equivalentes de la agregación condicional:
--      COUNT(*) FILTER (WHERE estado = 'rechazada')            -- PostgreSQL, SQLite, DuckDB
--      SUM(CASE WHEN estado = 'rechazada' THEN 1 ELSE 0 END)   -- portable: funciona en TODOS
--      COUNT(CASE WHEN estado = 'rechazada' THEN 1 END)        -- portable; sin ELSE da NULL,
--                                                                  y COUNT ignora el NULL
--      AVG((estado = 'rechazada')::int) * 100                  -- la tasa directamente
--    Todas recorren la tabla UNA sola vez. La alternativa con dos subconsultas
--    (SELECT COUNT(*) … WHERE rechazada) / (SELECT COUNT(*) …) la recorre dos veces.
--  • Si el denominador puede ser 0, protégete con NULLIF(COUNT(*), 0). Dividir entre NULL
--    da NULL en vez de un error.
--
-- 🔀 MySQL:
--      SELECT metodo, COUNT(*) AS total,
--             SUM(estado = 'rechazada') AS rechazadas,
--             ROUND(100 * AVG(estado = 'rechazada'), 2) AS tasa_rechazo_pct
--      FROM transacciones GROUP BY metodo ORDER BY tasa_rechazo_pct DESC;
--    En MySQL / es siempre decimal (7/2 = 3.5000); la división entera es DIV.
--    Un mismo cálculo puede dar resultados distintos según el motor.


-- =============================================================================
-- Ej. 14 · Estado de la cartera de facturas (pivot)   (6 filas)
-- =============================================================================
SELECT
    moneda,
    COUNT(*) FILTER (WHERE estado = 'pagada')                    AS pagadas,
    COUNT(*) FILTER (WHERE estado = 'pendiente')                 AS pendientes,
    COUNT(*) FILTER (WHERE estado = 'vencida')                   AS vencidas,
    COUNT(*) FILTER (WHERE estado = 'anulada')                   AS anuladas,
    SUM(total) FILTER (WHERE estado IN ('pendiente', 'vencida')) AS saldo_por_cobrar
FROM finanzas.facturas
GROUP BY moneda
ORDER BY moneda;
-- COP | 15221 | 4 | 1015 | 128 | 178365901.94 …

-- 💡 Pivot condicional
--  • Las columnas del pivot se escriben a mano: SQL necesita conocer las columnas del
--    resultado antes de ejecutar. Un pivot "dinámico" (una columna por cada valor que
--    exista) requiere SQL dinámico (día 9), crosstab() de tablefunc, o PIVOT en
--    Snowflake o DuckDB. En dbt se genera con el macro dbt_utils.pivot.
--  • Si un grupo no tiene facturas en ese estado: COUNT … FILTER da 0, pero SUM … FILTER
--    da NULL. Usa COALESCE(SUM(…) FILTER (…), 0) si el reporte necesita ceros.
--  • Pocas "pendientes" y muchas "vencidas" es normal en estos datos: al corte, casi todo
--    lo no cobrado ya pasó su fecha de vencimiento. Haremos el aging (0–30, 31–60, 61–90,
--    90+ días) el día 5.
--
-- 🔀 MySQL:
--      SUM(estado = 'pagada') AS pagadas, …,
--      SUM(CASE WHEN estado IN ('pendiente','vencida') THEN total END) AS saldo_por_cobrar
