-- =============================================================================
-- Día 3 · Bloque D · Agregaciones, GROUP BY y HAVING
-- =============================================================================


-- -----------------------------------------------------------------------------
-- Ej. 11 ⭐⭐ · KPIs de transacciones por moneda
-- -----------------------------------------------------------------------------
-- Para el comité mensual, resume las transacciones APROBADAS de septiembre 2026 (UTC).
-- Una fila por moneda con:
--   moneda, n_transacciones, monto_total, ticket_promedio (2 decimales),
--   monto_min, monto_max, cuentas_activas (cuentas distintas que transaccionaron)
-- Orden: n_transacciones descendente.
-- ⚠️ ¿Tendría sentido una fila de "total general" sumando monto_total?
--
-- Resultado esperado: 6 filas; la primera es
--   MXN | 11930 | 52401797.51 | 4392.44 | 20.58 | 552096.98 | 1134




-- -----------------------------------------------------------------------------
-- Ej. 12 ⭐ · Ciudades con más clientes
-- -----------------------------------------------------------------------------
-- Expansión quiere saber qué ciudades tienen al menos 100 clientes ACTIVOS.
-- Columnas: codigo_pais, ciudad, clientes_activos.
-- Orden: clientes_activos descendente.
-- Pregunta extra: ¿por qué conviene agrupar también por codigo_pais?
--
-- Resultado esperado: 10 filas; la primera es MX | Ciudad de México | 512, la última MX | Puebla | 104.
