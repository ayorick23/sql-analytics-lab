-- =============================================================================
-- Día 3 · Bloque A · SOLUCIONES · SELECT y WHERE
-- =============================================================================


-- =============================================================================
-- Ej. 01 · Catálogo de países
-- =============================================================================
SELECT
    codigo_pais,
    nombre                         AS pais,
    moneda,
    fecha_lanzamiento,
    ROUND(tasa_impuesto * 100, 1)  AS impuesto_pct
FROM comun.paises
ORDER BY fecha_lanzamiento, nombre;
-- 6 filas: GT, MX (las dos 2024-01-01; desempata el nombre), CO, SV, CR, PE.

-- 💡 Por qué así
--  • El desempate (`nombre`) es explícito. Sin él, GT y MX podrían salir en cualquier orden:
--    SQL no garantiza ningún orden que no pidas.
--  • `ORDER BY` puede usar el alias (`ORDER BY pais`) porque se evalúa DESPUÉS del SELECT.
--    `WHERE` no puede, porque se evalúa antes.
--  • `tasa_impuesto` es numeric, así que ROUND es exacto. Con float/double aparecerían
--    errores de representación (0.1600000001…). El dinero y las tasas van en numeric.
--
-- 🔀 MySQL: idéntica.


-- =============================================================================
-- Ej. 02 · Combinaciones de tipo y método de pago
-- =============================================================================
SELECT DISTINCT tipo, metodo
FROM fintech.transacciones
ORDER BY tipo, metodo;
-- 7 filas. Respuesta a la pregunta: no. Los retiros solo se hacen por 'atm' y los
-- 'cobro' son la única operación con tarjeta o QR.

-- 💡 Alternativa equivalente:
--      SELECT tipo, metodo FROM fintech.transacciones GROUP BY tipo, metodo ORDER BY 1, 2;
--    En PostgreSQL, DISTINCT y GROUP BY generan prácticamente el mismo plan (HashAggregate).
--    Usa DISTINCT cuando solo quieras quitar duplicados y GROUP BY cuando además vayas a agregar.
--  • DISTINCT se aplica a la FILA COMPLETA (tipo + metodo), no solo a la primera columna.
--  • ⚠️ Antipatrón: usar DISTINCT para "arreglar" filas duplicadas que salen de un JOIN mal
--    hecho. Oculta el problema (fan-out) y obliga a deduplicar 546 mil filas. Lo vemos el día 4.
--
-- 🔀 MySQL: idéntica.


-- =============================================================================
-- Ej. 03 · Altas de clientes de septiembre   (188 filas)
-- =============================================================================
SELECT cliente_id, nombre_comercial, codigo_pais, fecha_registro
FROM comercial.clientes
WHERE fecha_registro >= '2026-09-01'
  AND fecha_registro <  '2026-10-01'
ORDER BY fecha_registro;

-- ❌ Error típico (185 filas):
--      WHERE fecha_registro BETWEEN '2026-09-01' AND '2026-09-30'
--    Contra un timestamp, '2026-09-30' significa '2026-09-30 00:00:00', así que pierdes
--    todo lo que pasó el 30 después de medianoche (3 clientes aquí).
--
-- ⚠️ Funciona, pero es menos óptimo (188 filas):
--      WHERE fecha_registro::date BETWEEN '2026-09-01' AND '2026-09-30'
--      WHERE EXTRACT(YEAR FROM fecha_registro) = 2026 AND EXTRACT(MONTH FROM fecha_registro) = 9
--    Aplicar una función o un cast a la COLUMNA impide usar un índice sobre ella
--    (la consulta deja de ser "sargable"). El motor tiene que calcular la expresión en
--    TODAS las filas. Con 4 mil clientes no se nota; con 500 millones de eventos, sí.
--    Lo mediremos con EXPLAIN el día 10.
--
-- ✅ Regla: rangos SEMIABIERTOS [inicio, fin) y la columna "desnuda" a la izquierda.
--    Sirve igual para date, timestamp y timestamptz, y para cualquier granularidad
--    (día, mes, trimestre).
--
-- 🔀 MySQL: idéntica. En MySQL los literales de fecha se escriben igual ('2026-09-01').


-- =============================================================================
-- Ej. 04 · Rechazos por falta de fondos en Guatemala   (167)
-- =============================================================================
SELECT COUNT(*) AS rechazos
FROM fintech.transacciones
WHERE estado = 'rechazada'
  AND codigo_rechazo IN ('fondos_insuficientes', 'limite_excedido')
  AND moneda = 'GTQ'
  AND fecha_hora >= '2026-09-01'
  AND fecha_hora <  '2026-10-01';

-- ❌ Error típico (14,329):
--      WHERE estado = 'rechazada' AND codigo_rechazo = 'fondos_insuficientes'
--         OR codigo_rechazo = 'limite_excedido' AND moneda = 'GTQ' AND fecha_hora >= …
--    AND tiene MAYOR precedencia que OR, así que el motor lee:
--      (rechazada AND fondos_insuficientes [de CUALQUIER moneda y fecha])
--      OR (limite_excedido AND GTQ AND septiembre)
--
-- ✅ IN (...) evita el problema y además se lee mejor. Si necesitas OR, usa paréntesis
--    siempre, aunque creas que no hacen falta.
--  • `estado = 'rechazada'` es redundante si solo las rechazadas tienen codigo_rechazo,
--    pero no cuesta nada dejarlo. No confíes en reglas implícitas de los datos.
--
-- 🔀 MySQL: idéntica (misma precedencia).


-- =============================================================================
-- Ej. 05 · ¿Cuántos contactos usan Gmail?   (5448 | 1715 | 350)
-- =============================================================================
SELECT
    COUNT(*)                                                      AS total,
    COUNT(*) FILTER (WHERE LOWER(TRIM(email)) LIKE '%@gmail.com') AS con_gmail,
    COUNT(*) FILTER (WHERE email IS NULL OR TRIM(email) = 'N/A')  AS sin_email_valido
FROM raw.crm_contactos_export;

-- Lo que trae la tabla:
--   ' juan.soto@gmail.com '   → espacios al inicio y al final
--   'NATALIAROMERO@GMAIL.COM' → mayúsculas
--   'N/A' y NULL              → dos formas distintas de decir "no hay dato"
--
-- Resultados según el filtro:
--   email LIKE '%@gmail.com'               → 1258  (pierde mayúsculas y espacios)
--   email ILIKE '%@gmail.com'              → 1525  (pierde los que tienen espacios)
--   LOWER(TRIM(email)) LIKE '%@gmail.com'  → 1715  ✅
--   email ILIKE '%gmail%'                  → 1715 aquí, pero también aceptaría
--                                            'gmail@empresa.com' o '@gmail.com.mx'. Es demasiado laxo.
--
-- 💡 Lección de Analytics Engineering: esta limpieza (TRIM, LOWER, 'N/A' → NULL) NO se
--    repite en cada consulta. Se hace UNA vez en un modelo de staging (stg_crm__contactos)
--    y todo lo demás consume la columna limpia. Lo construiremos con dbt.
--  • FILTER es azúcar sintáctico de PostgreSQL; lo profundizamos en el bloque E.
--    Aquí permite sacar las tres métricas en una sola lectura de la tabla.
--
-- 🔀 MySQL:
--      SELECT COUNT(*) AS total,
--             SUM(LOWER(TRIM(email)) LIKE '%@gmail.com')    AS con_gmail,
--             SUM(email IS NULL OR TRIM(email) = 'N/A')     AS sin_email_valido
--      FROM crm_contactos_export;
--    En MySQL una comparación devuelve 1 o 0, así que SUM(condición) cuenta. Pero ojo:
--    si `email` es NULL, `LIKE` devuelve NULL y SUM lo ignora, que aquí es lo correcto.
--    Además, con la collation por defecto LIKE ya ignora mayúsculas; el LOWER
--    sobra, aunque no hace daño.
