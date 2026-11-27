-- =============================================================================
-- Día 3 · Bloque B · SOLUCIONES · NULL
-- =============================================================================


-- =============================================================================
-- Ej. 06 · Auditoría de completitud de clientes   (4395 | 4133 | 262 | 518 | 26)
-- =============================================================================
SELECT
    COUNT(*)                                   AS total,
    COUNT(industria)                           AS con_industria,
    COUNT(*) - COUNT(industria)                AS sin_industria,
    COUNT(*) - COUNT(telefono)                 AS sin_telefono,
    COUNT(*) FILTER (WHERE industria IS NULL
                       AND telefono  IS NULL)  AS sin_industria_ni_telefono
FROM comercial.clientes;

-- 💡 Claves
--  • COUNT(*) cuenta FILAS. COUNT(columna) cuenta los valores NO nulos de esa columna.
--    Esa diferencia es el truco del reto.
--  • Todas las funciones de agregación (SUM, AVG, MIN, MAX, COUNT(col)) IGNORAN los NULL.
--    Por eso AVG(x) no es igual a SUM(x) / COUNT(*) cuando hay nulos.
--  • COUNT(DISTINCT industria) = 8: los NULL tampoco cuentan como un valor distinto.
--    En cambio, GROUP BY industria SÍ crea un grupo para los NULL.
--  • Para mostrar el NULL con nombre: COALESCE(industria, 'sin_clasificar').
--
-- 🔀 MySQL: cambia el FILTER por SUM(industria IS NULL AND telefono IS NULL).
--    IFNULL(a, b) es la versión de MySQL con dos argumentos; COALESCE es estándar y
--    acepta N argumentos. Prefiere COALESCE, que funciona en todos lados.


-- =============================================================================
-- Ej. 07 · Clientes que no son de retail   (3354)
-- =============================================================================
SELECT COUNT(*) AS no_retail
FROM comercial.clientes
WHERE industria IS DISTINCT FROM 'retail';

-- Equivalentes (3354):
--      WHERE industria <> 'retail' OR industria IS NULL
--      WHERE COALESCE(industria, '') <> 'retail'     -- funciona, pero no es sargable
--
-- ❌ La trampa (3092):
--      WHERE industria <> 'retail'
--    Para los 262 clientes sin industria, NULL <> 'retail' da NULL (desconocido), no TRUE,
--    y WHERE descarta todo lo que no sea TRUE. 4395 − 1041 de retail = 3354,
--    pero esa consulta devuelve 3354 − 262 = 3092.
--
-- 💡 Lógica de tres valores (TRUE / FALSE / NULL):
--      NULL = NULL      → NULL      (por eso se escribe IS NULL y nunca = NULL)
--      NULL <> 'x'      → NULL
--      TRUE  AND NULL   → NULL      FALSE AND NULL → FALSE
--      TRUE  OR  NULL   → TRUE      FALSE OR  NULL → NULL
--      NOT NULL         → NULL
--    El caso más peligroso es `x NOT IN (lista que contiene un NULL)`: siempre devuelve
--    cero filas. Lo veremos con subconsultas el día 5.
--
-- 🔀 MySQL: no tiene IS DISTINCT FROM (llega en versiones recientes de otros motores).
--    Usa el operador null-safe:  WHERE NOT (industria <=> 'retail')
--    o la versión portable con OR … IS NULL.
