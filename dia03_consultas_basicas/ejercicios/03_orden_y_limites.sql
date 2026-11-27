-- =============================================================================
-- Día 3 · Bloque C · ORDER BY, LIMIT y empates
-- En este bloque el ORDEN es parte del resultado: compáralo fila por fila.
-- =============================================================================


-- -----------------------------------------------------------------------------
-- Ej. 08 ⭐⭐ · Reporte de bajas de Costa Rica
-- -----------------------------------------------------------------------------
-- Customer Success revisa la base de Costa Rica (codigo_pais = 'CR') con este orden:
--   1) primero los clientes dados de baja, del más reciente (fecha_baja) al más antiguo;
--   2) después los que siguen activos (fecha_baja nula);
--   3) desempate: fecha_registro ascendente y luego cliente_id.
-- Columnas: cliente_id, nombre_comercial, estado, fecha_registro, fecha_baja.
-- Muestra solo las primeras 15 filas.
--
-- Resultado esperado: la fila 1 es 3237 | Tienda López | churn | … | 2026-09-29
-- y las 15 filas son "churn". Si te salen clientes activos arriba, revisa la solución.




-- -----------------------------------------------------------------------------
-- Ej. 09 ⭐⭐ · Ejecutivos con las cuotas más altas
-- -----------------------------------------------------------------------------
-- Dirección comercial quiere premiar a "los 10 ejecutivos con la cuota de nuevo MRR
-- más alta" de septiembre 2026 (comercial.cuotas_ventas, mes = '2026-09-01').
-- Problema: hay muchos empates y no es justo dejar fuera a alguien con la misma cuota
-- que el décimo. Devuelve el top 10 INCLUYENDO EMPATES.
-- Columnas: ejecutivo_id, cuota_nuevo_mrr_usd.
--
-- Resultado esperado: 14 filas (8 con 200.00 y 6 con 150.00).




-- -----------------------------------------------------------------------------
-- Ej. 10 ⭐ · Directorio paginado
-- -----------------------------------------------------------------------------
-- La intranet muestra el directorio de empleados ACTIVOS (fecha_salida nula) en
-- páginas de 20, ordenado por apellido y nombre. Devuelve la PÁGINA 3.
-- Columnas: empleado_id, apellido, nombre, puesto.
-- Pregunta extra: ¿qué pasaría con la paginación si dos empleados se llamaran igual?
--
-- Resultado esperado: 20 filas; la primera es 367 | Contreras Rodríguez | Tomás.
