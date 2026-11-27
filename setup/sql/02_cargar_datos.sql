-- =============================================================================
-- PagaYa · Carga de CSVs (generados por setup/generar_datos.py)
-- Los CSVs se montan en el contenedor en /datos. El orden respeta las FK.
-- =============================================================================
\set ON_ERROR_STOP on
\echo 'Cargando datos de PagaYa...'

COPY comun.paises                      FROM '/datos/comun.paises.csv'                      WITH (FORMAT csv, HEADER true);
COPY comun.tipos_cambio                FROM '/datos/comun.tipos_cambio.csv'                WITH (FORMAT csv, HEADER true);

COPY rrhh.departamentos                FROM '/datos/rrhh.departamentos.csv'                WITH (FORMAT csv, HEADER true);
COPY rrhh.empleados                    FROM '/datos/rrhh.empleados.csv'                    WITH (FORMAT csv, HEADER true);
COPY rrhh.historial_salarios           FROM '/datos/rrhh.historial_salarios.csv'           WITH (FORMAT csv, HEADER true);
COPY rrhh.ausencias                    FROM '/datos/rrhh.ausencias.csv'                    WITH (FORMAT csv, HEADER true);
COPY rrhh.evaluaciones                 FROM '/datos/rrhh.evaluaciones.csv'                 WITH (FORMAT csv, HEADER true);

COPY marketing.canales                 FROM '/datos/marketing.canales.csv'                 WITH (FORMAT csv, HEADER true);
COPY marketing.campanas                FROM '/datos/marketing.campanas.csv'                WITH (FORMAT csv, HEADER true);
COPY marketing.gasto_diario            FROM '/datos/marketing.gasto_diario.csv'            WITH (FORMAT csv, HEADER true);
COPY marketing.leads                   FROM '/datos/marketing.leads.csv'                   WITH (FORMAT csv, HEADER true);

COPY comercial.planes                  FROM '/datos/comercial.planes.csv'                  WITH (FORMAT csv, HEADER true);
COPY comercial.clientes                FROM '/datos/comercial.clientes.csv'                WITH (FORMAT csv, HEADER true);
COPY comercial.suscripciones           FROM '/datos/comercial.suscripciones.csv'           WITH (FORMAT csv, HEADER true);
COPY comercial.oportunidades           FROM '/datos/comercial.oportunidades.csv'           WITH (FORMAT csv, HEADER true);
COPY comercial.oportunidades_historial FROM '/datos/comercial.oportunidades_historial.csv' WITH (FORMAT csv, HEADER true);
COPY comercial.cuotas_ventas           FROM '/datos/comercial.cuotas_ventas.csv'           WITH (FORMAT csv, HEADER true);

COPY marketing.eventos_web             FROM '/datos/marketing.eventos_web.csv'             WITH (FORMAT csv, HEADER true);

COPY fintech.cuentas                   FROM '/datos/fintech.cuentas.csv'                   WITH (FORMAT csv, HEADER true);
COPY fintech.transacciones             FROM '/datos/fintech.transacciones.csv'             WITH (FORMAT csv, HEADER true);
COPY fintech.prestamos                 FROM '/datos/fintech.prestamos.csv'                 WITH (FORMAT csv, HEADER true);
COPY fintech.cuotas_prestamo           FROM '/datos/fintech.cuotas_prestamo.csv'           WITH (FORMAT csv, HEADER true);
COPY fintech.pagos_prestamo            FROM '/datos/fintech.pagos_prestamo.csv'            WITH (FORMAT csv, HEADER true);

COPY finanzas.facturas                 FROM '/datos/finanzas.facturas.csv'                 WITH (FORMAT csv, HEADER true);
COPY finanzas.cobros                   FROM '/datos/finanzas.cobros.csv'                   WITH (FORMAT csv, HEADER true);
COPY finanzas.presupuesto              FROM '/datos/finanzas.presupuesto.csv'              WITH (FORMAT csv, HEADER true);

COPY raw.crm_contactos_export          FROM '/datos/raw.crm_contactos_export.csv'          WITH (FORMAT csv, HEADER true);
COPY raw.eventos_pagos_api             FROM '/datos/raw.eventos_pagos_api.csv'             WITH (FORMAT csv, HEADER true);

-- Estadísticas para el optimizador (se omiten los catálogos del sistema si no eres superusuario)
SET client_min_messages = error;
ANALYZE;
RESET client_min_messages;

-- La "fecha de hoy" de los datos. Úsala en lugar de CURRENT_DATE para que
-- tus resultados coincidan con las soluciones.
CREATE OR REPLACE FUNCTION comun.fecha_corte() RETURNS date
    LANGUAGE sql IMMUTABLE AS $$ SELECT DATE '2026-09-30' $$;

\echo 'Carga completa.'
