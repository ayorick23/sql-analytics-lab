-- =============================================================================
-- Día 3 · Bloque E · Agregación condicional y pivot
-- =============================================================================


-- -----------------------------------------------------------------------------
-- Ej. 13 ⭐⭐ · Tasa de rechazo por método de pago
-- -----------------------------------------------------------------------------
-- Producto sospecha que las tarjetas se rechazan más que las transferencias.
-- Con TODO el histórico de fintech.transacciones, una fila por metodo:
--   metodo, total, rechazadas, tasa_rechazo_pct (porcentaje con 2 decimales)
-- Orden: tasa_rechazo_pct descendente.
-- Hazlo en UNA sola pasada por la tabla (sin subconsultas).
--
-- Resultado esperado: 5 filas; la primera es tarjeta_credito | 134716 | 7632 | 5.67
-- Si todas tus tasas salen 0, lee la solución.




-- -----------------------------------------------------------------------------
-- Ej. 14 ⭐⭐ · Estado de la cartera de facturas (pivot)
-- -----------------------------------------------------------------------------
-- Finanzas quiere una matriz con monedas en filas y estados en columnas:
--   moneda, pagadas, pendientes, vencidas, anuladas,
--   saldo_por_cobrar (suma de `total` de las facturas pendientes o vencidas)
-- Orden: moneda.
--
-- Resultado esperado: 6 filas; la de COP es
--   COP | 15221 | 4 | 1015 | 128 | 178365901.94
