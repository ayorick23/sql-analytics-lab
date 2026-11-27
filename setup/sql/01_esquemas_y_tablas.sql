-- =============================================================================
-- PagaYa · Esquemas y tablas
-- Se ejecuta automáticamente la primera vez que se levanta el contenedor.
-- NOTA: a propósito solo existen las PK, FK y UNIQUE. No hay índices adicionales:
--       los crearemos (y mediremos su efecto) en el día 10 de optimización.
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS comun;
CREATE SCHEMA IF NOT EXISTS rrhh;
CREATE SCHEMA IF NOT EXISTS marketing;
CREATE SCHEMA IF NOT EXISTS comercial;
CREATE SCHEMA IF NOT EXISTS fintech;
CREATE SCHEMA IF NOT EXISTS finanzas;
CREATE SCHEMA IF NOT EXISTS raw;

COMMENT ON SCHEMA comun     IS 'Catálogos compartidos: países y tipos de cambio';
COMMENT ON SCHEMA rrhh      IS 'Recursos humanos: empleados, salarios, ausencias, evaluaciones';
COMMENT ON SCHEMA marketing IS 'Canales, campañas, gasto publicitario, leads y eventos web';
COMMENT ON SCHEMA comercial IS 'Clientes, planes, suscripciones y pipeline de ventas (CRM)';
COMMENT ON SCHEMA fintech   IS 'Producto financiero: cuentas, transacciones y préstamos';
COMMENT ON SCHEMA finanzas  IS 'Facturación, cobranza y presupuesto';
COMMENT ON SCHEMA raw       IS 'Datos crudos tal como llegan de sistemas fuente (sucios, sin tipos)';

-- ---------------------------------------------------------------- comun
CREATE TABLE comun.paises (
    codigo_pais       char(2) PRIMARY KEY,
    nombre            text    NOT NULL,
    moneda            char(3) NOT NULL,
    zona_horaria      text    NOT NULL,
    fecha_lanzamiento date    NOT NULL,
    tasa_impuesto     numeric(5,4) NOT NULL
);

CREATE TABLE comun.tipos_cambio (
    fecha            date    NOT NULL,
    moneda           char(3) NOT NULL,
    unidades_por_usd numeric(14,6) NOT NULL,
    PRIMARY KEY (fecha, moneda)
);

-- ---------------------------------------------------------------- rrhh
CREATE TABLE rrhh.departamentos (
    departamento_id smallint PRIMARY KEY,
    nombre          text NOT NULL,
    centro_costo    text NOT NULL
);

CREATE TABLE rrhh.empleados (
    empleado_id      integer PRIMARY KEY,
    nombre           text NOT NULL,
    apellido         text NOT NULL,
    email            text NOT NULL UNIQUE,
    genero           text NOT NULL,
    fecha_nacimiento date NOT NULL,
    fecha_ingreso    date NOT NULL,
    fecha_salida     date,
    motivo_salida    text,
    departamento_id  smallint NOT NULL REFERENCES rrhh.departamentos,
    puesto           text NOT NULL,
    nivel            text NOT NULL,
    jefe_id          integer REFERENCES rrhh.empleados (empleado_id),
    codigo_pais      char(2) NOT NULL REFERENCES comun.paises,
    modalidad        text NOT NULL
);

CREATE TABLE rrhh.historial_salarios (
    empleado_id         integer NOT NULL REFERENCES rrhh.empleados,
    fecha_inicio        date    NOT NULL,
    fecha_fin           date,
    salario_mensual_usd numeric(10,2) NOT NULL,
    nivel               text NOT NULL,
    motivo              text NOT NULL,
    PRIMARY KEY (empleado_id, fecha_inicio)
);

CREATE TABLE rrhh.ausencias (
    ausencia_id  integer PRIMARY KEY,
    empleado_id  integer NOT NULL REFERENCES rrhh.empleados,
    tipo         text NOT NULL,
    fecha_inicio date NOT NULL,
    fecha_fin    date NOT NULL,
    estado       text NOT NULL
);

CREATE TABLE rrhh.evaluaciones (
    evaluacion_id    integer PRIMARY KEY,
    empleado_id      integer  NOT NULL REFERENCES rrhh.empleados,
    periodo          text     NOT NULL,
    calificacion     smallint NOT NULL,
    evaluador_id     integer  NOT NULL REFERENCES rrhh.empleados (empleado_id),
    fecha_evaluacion date     NOT NULL
);

-- ---------------------------------------------------------------- marketing
CREATE TABLE marketing.canales (
    canal_id smallint PRIMARY KEY,
    codigo   text NOT NULL UNIQUE,
    nombre   text NOT NULL,
    tipo     text NOT NULL
);

CREATE TABLE marketing.campanas (
    campana_id      integer PRIMARY KEY,
    nombre          text     NOT NULL,
    canal_id        smallint NOT NULL REFERENCES marketing.canales,
    codigo_pais     char(2)  NOT NULL REFERENCES comun.paises,
    objetivo        text     NOT NULL,
    fecha_inicio    date     NOT NULL,
    fecha_fin       date     NOT NULL,
    presupuesto_usd numeric(12,2) NOT NULL,
    estado          text     NOT NULL
);

CREATE TABLE marketing.gasto_diario (
    fecha                   date    NOT NULL,
    campana_id              integer NOT NULL REFERENCES marketing.campanas,
    impresiones             integer NOT NULL,
    clics                   integer NOT NULL,
    conversiones_plataforma integer NOT NULL,
    gasto_usd               numeric(12,2) NOT NULL,
    PRIMARY KEY (fecha, campana_id)
);

CREATE TABLE marketing.leads (
    lead_id         integer PRIMARY KEY,
    fecha_creacion  timestamptz NOT NULL,
    visitante_id    text,
    nombre_contacto text NOT NULL,
    email           text NOT NULL,
    empresa         text NOT NULL,
    tamano_empresa  text NOT NULL,
    codigo_pais     char(2)  NOT NULL REFERENCES comun.paises,
    canal_id        smallint NOT NULL REFERENCES marketing.canales,
    campana_id      integer  REFERENCES marketing.campanas
);

CREATE TABLE marketing.eventos_web (
    evento_id    bigint PRIMARY KEY,
    visitante_id text NOT NULL,
    cliente_id   integer,          -- FK agregada abajo (comercial.clientes aún no existe)
    fecha_hora   timestamptz NOT NULL,
    tipo_evento  text NOT NULL,
    pagina       text NOT NULL,
    dispositivo  text NOT NULL,
    codigo_pais  char(2) NOT NULL REFERENCES comun.paises,
    utm_source   text,
    utm_medium   text,
    utm_campaign text
);

-- ---------------------------------------------------------------- comercial
CREATE TABLE comercial.planes (
    plan_id          smallint PRIMARY KEY,
    nombre           text NOT NULL,
    precio_lista_usd numeric(10,2) NOT NULL,
    comision_pct     numeric(6,4)  NOT NULL
);

CREATE TABLE comercial.clientes (
    cliente_id       integer PRIMARY KEY,
    lead_id          integer NOT NULL UNIQUE REFERENCES marketing.leads,
    razon_social     text NOT NULL,
    nombre_comercial text NOT NULL,
    industria        text,
    tamano_empresa   text NOT NULL,
    codigo_pais      char(2) NOT NULL REFERENCES comun.paises,
    ciudad           text NOT NULL,
    email_contacto   text NOT NULL,
    telefono         text,
    fecha_registro   timestamptz NOT NULL,
    ejecutivo_id     integer REFERENCES rrhh.empleados (empleado_id),
    estado           text NOT NULL,
    fecha_baja       date
);

ALTER TABLE marketing.eventos_web
    ADD FOREIGN KEY (cliente_id) REFERENCES comercial.clientes;

CREATE TABLE comercial.suscripciones (
    suscripcion_id     integer PRIMARY KEY,
    cliente_id         integer  NOT NULL REFERENCES comercial.clientes,
    plan_id            smallint NOT NULL REFERENCES comercial.planes,
    fecha_inicio       date     NOT NULL,
    fecha_fin          date,
    precio_mensual_usd numeric(10,2) NOT NULL,
    tipo_movimiento    text     NOT NULL,
    motivo_baja        text
);

CREATE TABLE comercial.oportunidades (
    oportunidad_id             integer PRIMARY KEY,
    lead_id                    integer  NOT NULL REFERENCES marketing.leads,
    cliente_id                 integer  REFERENCES comercial.clientes,
    ejecutivo_id               integer  NOT NULL REFERENCES rrhh.empleados (empleado_id),
    plan_id                    smallint NOT NULL REFERENCES comercial.planes,
    monto_mensual_estimado_usd numeric(10,2) NOT NULL,
    etapa_actual               text NOT NULL,
    fecha_creacion             date NOT NULL,
    fecha_cierre               date,
    motivo_perdida             text
);

CREATE TABLE comercial.oportunidades_historial (
    oportunidad_id integer NOT NULL REFERENCES comercial.oportunidades,
    etapa          text    NOT NULL,
    fecha_cambio   date    NOT NULL,
    PRIMARY KEY (oportunidad_id, etapa)
);

CREATE TABLE comercial.cuotas_ventas (
    ejecutivo_id        integer NOT NULL REFERENCES rrhh.empleados (empleado_id),
    mes                 date    NOT NULL,
    cuota_nuevo_mrr_usd numeric(10,2) NOT NULL,
    PRIMARY KEY (ejecutivo_id, mes)
);

-- ---------------------------------------------------------------- fintech
CREATE TABLE fintech.cuentas (
    cuenta_id      integer PRIMARY KEY,
    cliente_id     integer NOT NULL REFERENCES comercial.clientes,
    numero_cuenta  text    NOT NULL UNIQUE,
    moneda         char(3) NOT NULL,
    fecha_apertura date    NOT NULL,
    fecha_cierre   date,
    estado         text    NOT NULL
);

CREATE TABLE fintech.transacciones (
    transaccion_id bigint PRIMARY KEY,
    cuenta_id      integer NOT NULL REFERENCES fintech.cuentas,
    fecha_hora     timestamptz NOT NULL,
    tipo           text NOT NULL,
    metodo         text NOT NULL,
    monto          numeric(14,2) NOT NULL,
    moneda         char(3) NOT NULL,
    estado         text NOT NULL,
    codigo_rechazo text,
    es_fraude      boolean NOT NULL,
    metadata       jsonb
);

CREATE TABLE fintech.prestamos (
    prestamo_id        integer PRIMARY KEY,
    cliente_id         integer NOT NULL REFERENCES comercial.clientes,
    analista_id        integer NOT NULL REFERENCES rrhh.empleados (empleado_id),
    fecha_desembolso   date    NOT NULL,
    monto_principal    numeric(14,2) NOT NULL,
    moneda             char(3) NOT NULL,
    tasa_interes_anual numeric(6,4)  NOT NULL,
    plazo_meses        smallint NOT NULL,
    proposito          text NOT NULL,
    estado             text NOT NULL
);

CREATE TABLE fintech.cuotas_prestamo (
    prestamo_id       integer  NOT NULL REFERENCES fintech.prestamos,
    numero_cuota      smallint NOT NULL,
    fecha_vencimiento date     NOT NULL,
    monto_capital     numeric(14,2) NOT NULL,
    monto_interes     numeric(14,2) NOT NULL,
    monto_cuota       numeric(14,2) NOT NULL,
    PRIMARY KEY (prestamo_id, numero_cuota)
);

CREATE TABLE fintech.pagos_prestamo (
    pago_id      integer PRIMARY KEY,
    prestamo_id  integer  NOT NULL,
    numero_cuota smallint NOT NULL,
    fecha_pago   date     NOT NULL,
    monto_pagado numeric(14,2) NOT NULL,
    canal_pago   text     NOT NULL,
    FOREIGN KEY (prestamo_id, numero_cuota) REFERENCES fintech.cuotas_prestamo
);

-- ---------------------------------------------------------------- finanzas
CREATE TABLE finanzas.facturas (
    factura_id        integer PRIMARY KEY,
    numero_factura    text    NOT NULL UNIQUE,
    cliente_id        integer NOT NULL REFERENCES comercial.clientes,
    concepto          text    NOT NULL,
    periodo           date    NOT NULL,
    fecha_emision     date    NOT NULL,
    fecha_vencimiento date    NOT NULL,
    moneda            char(3) NOT NULL,
    subtotal          numeric(14,2) NOT NULL,
    impuesto          numeric(14,2) NOT NULL,
    total             numeric(14,2) NOT NULL,
    estado            text    NOT NULL
);

CREATE TABLE finanzas.cobros (
    cobro_id    integer PRIMARY KEY,
    factura_id  integer NOT NULL REFERENCES finanzas.facturas,
    fecha_cobro date    NOT NULL,
    monto       numeric(14,2) NOT NULL,
    metodo      text    NOT NULL
);

CREATE TABLE finanzas.presupuesto (
    mes            date    NOT NULL,
    codigo_pais    char(2) NOT NULL REFERENCES comun.paises,
    metrica        text    NOT NULL,
    valor_objetivo numeric(14,2) NOT NULL,
    PRIMARY KEY (mes, codigo_pais, metrica)
);

-- ---------------------------------------------------------------- raw (todo texto, sin llaves)
CREATE TABLE raw.crm_contactos_export (
    id_contacto     text,
    nombre_completo text,
    email           text,
    telefono        text,
    empresa         text,
    pais            text,
    fecha_alta      text,
    monto_potencial text,
    etapa           text
);

CREATE TABLE raw.eventos_pagos_api (
    id_ingesta  bigint,
    event_id    text,
    tipo_evento text,
    recibido_en timestamptz,
    payload     text
);
