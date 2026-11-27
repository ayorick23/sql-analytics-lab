-- =============================================================================
-- Día 3 · Bloque F · ROLLUP, CUBE y GROUPING SETS
-- =============================================================================


-- -----------------------------------------------------------------------------
-- Ej. 15 ⭐⭐ · Headcount con subtotales
-- -----------------------------------------------------------------------------
-- RRHH quiere el headcount ACTIVO (fecha_salida nula) por país y modalidad, con un
-- subtotal por país y un total general, todo en una sola consulta:
--   pais       → codigo_pais, o 'TOTAL' en la fila del total general
--   modalidad  → la modalidad, 'Subtotal' en la fila del subtotal de cada país, '' en el total
--   headcount
-- Orden: cada país con sus modalidades alfabéticas y su Subtotal debajo; TOTAL al final.
--
-- Resultado esperado: 25 filas. Las primeras son
--   CO | hibrido | 19 · CO | presencial | 10 · CO | remoto | 8 · CO | Subtotal | 37
-- y la última es TOTAL | | 261




-- -----------------------------------------------------------------------------
-- Ej. 16 ⭐⭐⭐ · MRR vigente por plan  (pregunta típica de entrevista de AE)
-- -----------------------------------------------------------------------------
-- El MRR (Monthly Recurring Revenue) es la suma del precio mensual de las suscripciones
-- VIGENTES a una fecha. Calcúlalo a la fecha de corte, comun.fecha_corte().
-- Recuerda: comercial.suscripciones es SCD2, `fecha_fin` es EXCLUSIVA y NULL = vigente.
-- Una fila por plan_id más una fila TOTAL:
--   plan          → plan_id como texto, o 'TOTAL'
--   suscripciones → número de suscripciones vigentes
--   clientes      → clientes distintos
--   mrr_usd
-- Orden: plan_id y TOTAL al final.
-- Pregunta extra: ¿por qué suscripciones = clientes? ¿Qué te dice eso de la tabla?
--
-- Resultado esperado: 4 filas; la última es TOTAL | 3111 | 3111 | 175018.50
-- Si te dio 175138.50, revisa la regla de fecha_fin. Si te dio NULL, revisa los NULL.
