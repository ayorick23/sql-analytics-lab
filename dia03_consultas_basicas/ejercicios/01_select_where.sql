-- =============================================================================
-- Día 3 · Bloque A · SELECT y WHERE
-- Escribe tu consulta debajo de cada enunciado. Usa el "Resultado esperado" como control.
-- =============================================================================


-- -----------------------------------------------------------------------------
-- Ej. 01 ⭐ · Catálogo de países
-- -----------------------------------------------------------------------------
-- El equipo de producto quiere una tabla simple de los países donde opera PagaYa.
-- Columnas: codigo_pais, pais (el nombre), moneda, fecha_lanzamiento e
--           impuesto_pct (la tasa como porcentaje con 1 decimal: 0.1600 → 16.0).
-- Orden: primero los más antiguos; si dos países se lanzaron el mismo día, alfabético por nombre.
--
-- Resultado esperado: 6 filas; la primera es GT | Guatemala | GTQ | 2024-01-01 | 12.0




-- -----------------------------------------------------------------------------
-- Ej. 02 ⭐ · Combinaciones de tipo y método de pago
-- -----------------------------------------------------------------------------
-- Un ingeniero nuevo pregunta qué combinaciones de `tipo` y `metodo` existen en
-- fintech.transacciones (por ejemplo, ¿un retiro puede hacerse con QR?).
-- Devuelve cada combinación una sola vez, ordenada por tipo y luego por método.
--
-- Resultado esperado: 7 filas.




-- -----------------------------------------------------------------------------
-- Ej. 03 ⭐⭐ · Altas de clientes de septiembre
-- -----------------------------------------------------------------------------
-- Marketing quiere la lista de clientes registrados en septiembre de 2026 (UTC).
-- Columnas: cliente_id, nombre_comercial, codigo_pais, fecha_registro.
-- Orden: fecha_registro ascendente.
-- ⚠️ fecha_registro es timestamptz, no date. Piensa en qué pasa con un cliente que se
--    registró el 30 de septiembre a las 15:00.
--
-- Resultado esperado: 188 filas. Si te salen 185, revisa la solución.




-- -----------------------------------------------------------------------------
-- Ej. 04 ⭐⭐ · Rechazos por falta de fondos en Guatemala
-- -----------------------------------------------------------------------------
-- Riesgo quiere saber cuántas transacciones en GTQ fueron RECHAZADAS en septiembre
-- de 2026 (UTC) con código 'fondos_insuficientes' o 'limite_excedido'.
-- Devuelve un solo número.
--
-- Resultado esperado: 167. Si te dio más de 14 mil, revisa tus paréntesis.




-- -----------------------------------------------------------------------------
-- Ej. 05 ⭐⭐ · ¿Cuántos contactos usan Gmail?
-- -----------------------------------------------------------------------------
-- La exportación del CRM viejo (raw.crm_contactos_export) llega SIN LIMPIAR.
-- Antes de una campaña de email, calcula en una sola fila:
--   total            → filas de la tabla
--   con_gmail        → contactos cuyo email es de @gmail.com
--   sin_email_valido → email nulo o con el valor de relleno 'N/A'
-- Pista: mira 20 emails al azar antes de escribir el filtro
--        (SELECT email FROM raw.crm_contactos_export ORDER BY random() LIMIT 20;).
--
-- Resultado esperado: 5448 | 1715 | 350
