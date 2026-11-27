-- =============================================================================
-- Día 3 · Bloque B · NULL
-- =============================================================================


-- -----------------------------------------------------------------------------
-- Ej. 06 ⭐ · Auditoría de completitud de clientes
-- -----------------------------------------------------------------------------
-- Data Quality quiere una sola fila sobre comercial.clientes con:
--   total, con_industria, sin_industria, sin_telefono, sin_industria_ni_telefono
-- Reto: resuelve con_industria y sin_industria SIN escribir "IS NULL".
--
-- Resultado esperado: 4395 | 4133 | 262 | 518 | 26




-- -----------------------------------------------------------------------------
-- Ej. 07 ⭐⭐ · Clientes que no son de retail
-- -----------------------------------------------------------------------------
-- El equipo de retail ya tiene su propia campaña. Cuenta todos los clientes cuya
-- industria NO es 'retail', incluidos los que no tienen industria registrada,
-- porque tampoco sabemos que sean de retail.
-- Devuelve: no_retail (un número).
--
-- Resultado esperado: 3354. Si te dio 3092, perdiste a alguien en el camino.
