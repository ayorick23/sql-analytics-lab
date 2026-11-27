# Diccionario de datos · PagaYa

**PagaYa** es una fintech latinoamericana fundada en 2022 que ofrece a PYMEs una cuenta digital para
**cobrar** (tarjeta, QR), **mover dinero** (transferencias, pagos a proveedores) y acceder a **crédito**.
Monetiza por **suscripción mensual** (planes Básico/Pro/Empresarial) y por **comisión sobre lo cobrado** (TPV).

| Dato clave | Valor |
|---|---|
| Fecha de corte ("hoy") | **2026-09-30** → usa `comun.fecha_corte()` en vez de `CURRENT_DATE` |
| Inicio comercial | 2024-01-01 (MX y GT). Expansión: CO 2024-04, SV 2024-07, CR 2025-01, PE 2025-06 |
| Lanzamiento de crédito | 2024-06 |
| Cambio de precio | Plan Básico pasa de USD 19 a USD 22 para suscripciones iniciadas desde 2025-07-01 |
| Zona horaria de la BD | UTC (los `timestamptz` se muestran en UTC; convierte con `AT TIME ZONE`) |

> Convención SCD tipo 2 en todo el modelo: **`fecha_fin` es EXCLUSIVA** y `NULL` significa "vigente".
> Un registro está vigente en la fecha `d` si `fecha_inicio <= d AND (fecha_fin IS NULL OR d < fecha_fin)`.

---

## `comun`

### `comun.paises`
| Columna | Tipo | Descripción |
|---|---|---|
| codigo_pais (PK) | char(2) | ISO-2: MX, GT, CO, SV, CR, PE |
| nombre | text | |
| moneda | char(3) | Moneda local (SV usa USD) |
| zona_horaria | text | Nombre IANA, ej. `America/Guatemala` |
| fecha_lanzamiento | date | Inicio de operaciones comerciales en el país |
| tasa_impuesto | numeric | IVA aplicado en facturación (0.12 = 12%) |

### `comun.tipos_cambio`
| Columna | Tipo | Descripción |
|---|---|---|
| fecha (PK) | date | **Solo días hábiles publicados**: sin fines de semana, sin algunos feriados y con huecos ocasionales del proveedor |
| moneda (PK) | char(3) | MXN, GTQ, COP, CRC, PEN. **USD no aparece** (su tasa es 1) |
| unidades_por_usd | numeric | Cuántas unidades de moneda local equivalen a 1 USD → `monto_usd = monto_local / unidades_por_usd` |

⚠️ Para convertir una transacción de sábado necesitas la **última tasa disponible** (forward fill).

---

## `rrhh`

### `rrhh.departamentos`
`departamento_id` (PK), `nombre`, `centro_costo`.

### `rrhh.empleados`
| Columna | Descripción |
|---|---|
| empleado_id (PK) | Correlativo por fecha de ingreso |
| nombre, apellido, email, genero (`F`/`M`/`NB`), fecha_nacimiento | |
| fecha_ingreso / fecha_salida | `fecha_salida` = último día laborado; NULL si sigue activo |
| motivo_salida | `renuncia`, `despido`, `fin_contrato` |
| departamento_id (FK) | |
| puesto | Ej. `Ejecutivo de Ventas`, `Ingeniero de Software`, `Analista de Riesgo` |
| nivel | **Nivel actual**: Junior, Mid, Senior, Manager, Director, C-Level (el histórico está en `historial_salarios`) |
| jefe_id (FK → empleados) | Jerarquía (CEO tiene NULL) → ideal para CTE recursivo |
| codigo_pais (FK), modalidad (`remoto`/`hibrido`/`presencial`) | |

### `rrhh.historial_salarios` (SCD2)
`empleado_id`, `fecha_inicio`, `fecha_fin` (exclusiva), `salario_mensual_usd`, `nivel`, `motivo`
(`contratacion`, `ajuste_anual`, `promocion`). Los ajustes ocurren en abril; promociones en abril u octubre.

### `rrhh.ausencias`
`ausencia_id`, `empleado_id`, `tipo` (`vacaciones`/`enfermedad`/`permiso`), `fecha_inicio`, `fecha_fin`
(**inclusiva**, días calendario), `estado` (`aprobada`/`rechazada`).

### `rrhh.evaluaciones`
`evaluacion_id`, `empleado_id`, `periodo` (`2024-S1` … `2026-S1`), `calificacion` (1–5), `evaluador_id`, `fecha_evaluacion`.

---

## `marketing`

### `marketing.canales`
| canal_id | codigo | tipo |
|---|---|---|
| 1 | google_ads | pago |
| 2 | meta_ads | pago |
| 3 | linkedin_ads | pago |
| 4 | tiktok_ads | pago (desde 2025) |
| 5 | organico | organico |
| 6 | referido | organico |
| 7 | email | propio |
| 8 | eventos | propio |
| 9 | outbound | ventas |

### `marketing.campanas`
`campana_id`, `nombre` (patrón `PAIS_CANAL_AÑOQn_objetivo_n`), `canal_id`, `codigo_pais`,
`objetivo` (`adquisicion`/`retargeting`/`branding`), `fecha_inicio`, `fecha_fin` (planificada, inclusiva),
`presupuesto_usd`, `estado`.

### `marketing.gasto_diario`
PK (`fecha`, `campana_id`). `impresiones`, `clics`, `conversiones_plataforma`, `gasto_usd`.
⚠️ Hay días sin entrega (sin fila). `conversiones_plataforma` es lo que **reporta la plataforma de anuncios**, y
siempre es mayor que los leads reales del CRM, igual que en la vida real.

### `marketing.leads`
| Columna | Descripción |
|---|---|
| lead_id (PK) | |
| fecha_creacion | timestamptz |
| visitante_id | Cookie del sitio web → une con `eventos_web`. NULL para leads offline (eventos, outbound) |
| nombre_contacto, email, empresa, tamano_empresa (`micro`/`pequena`/`mediana`) | |
| codigo_pais, canal_id | |
| campana_id | Solo para canales pagados |

⚠️ Un mismo email puede aparecer en más de un lead (la persona se registró dos veces).

### `marketing.eventos_web` (~290 mil filas)
`evento_id`, `visitante_id`, `cliente_id` (solo después de activar cuenta), `fecha_hora`, `tipo_evento`,
`pagina`, `dispositivo`, `codigo_pais`, `utm_source`, `utm_medium`, `utm_campaign`.

Tipos de evento (funnel): `page_view` → `registro_iniciado` → `registro_completado` → `kyc_enviado` →
`cuenta_activada` → `primera_transaccion`.
No hay columna de sesión: **tú la construyes** (regla estándar: 30 min de inactividad = nueva sesión).
Los visitantes que se convirtieron suelen tener varias sesiones previas con distintos UTM. Eso sirve para comparar
atribución *first-touch* contra *last-touch*.

---

## `comercial`

### `comercial.planes`
| plan_id | nombre | precio_lista_usd (actual) | comision_pct |
|---|---|---|---|
| 1 | Básico | 22.00 (antes 19.00) | 2.90% |
| 2 | Pro | 49.00 | 2.50% |
| 3 | Empresarial | 149.00 | 1.90% |

### `comercial.clientes`
| Columna | Descripción |
|---|---|
| cliente_id (PK) | |
| lead_id (FK, UNIQUE) | Lead de origen → de ahí sale el canal/campaña de adquisición |
| razon_social, nombre_comercial | |
| industria | ⚠️ ~6% NULL (no capturada) |
| tamano_empresa, codigo_pais, ciudad, email_contacto, telefono (⚠️ ~12% NULL) | |
| fecha_registro | timestamptz (⚠️ en UTC; algunos registros de la noche del 30-sep local aparecen como 1-oct en UTC) |
| ejecutivo_id (FK → empleados) | Solo clientes cerrados por ventas (sales-led); NULL = self-serve |
| estado | `activo` / `churn` (estado **actual**) |
| fecha_baja | Fecha del último churn (NULL si activo) |

### `comercial.suscripciones` (SCD2)
`suscripcion_id`, `cliente_id`, `plan_id`, `fecha_inicio`, `fecha_fin` (exclusiva, NULL = vigente),
`precio_mensual_usd` (precio real pagado; en ventas consultivas puede tener descuento),
`tipo_movimiento` (`alta`, `upgrade`, `downgrade`, `reactivacion`), `motivo_baja` (solo en la fila donde ocurre churn).
Un cliente puede churnear y **reactivarse** meses después (hay huecos entre suscripciones).

### `comercial.oportunidades` (CRM)
`oportunidad_id`, `lead_id`, `cliente_id` (si se ganó), `ejecutivo_id`, `plan_id` propuesto,
`monto_mensual_estimado_usd`, `etapa_actual`, `fecha_creacion`, `fecha_cierre` (NULL si sigue abierta), `motivo_perdida`.

### `comercial.oportunidades_historial`
PK (`oportunidad_id`, `etapa`) + `fecha_cambio`. Etapas en orden:
`prospecto` → `calificada` → `propuesta` → `negociacion` → `ganada` | `perdida` (se puede perder en cualquier etapa).

### `comercial.cuotas_ventas`
PK (`ejecutivo_id`, `mes`) + `cuota_nuevo_mrr_usd`: meta mensual de nuevo MRR por ejecutivo (incluye meses futuros hasta dic-2026).

---

## `fintech`

### `fintech.cuentas`
`cuenta_id`, `cliente_id`, `numero_cuenta`, `moneda` (local; ~15% de clientes tiene además una cuenta en USD),
`fecha_apertura`, `fecha_cierre`, `estado` (`activa`/`cerrada`/`bloqueada`).

### `fintech.transacciones` (~546 mil filas)
| Columna | Descripción |
|---|---|
| transaccion_id (PK) | Correlativo por fecha_hora |
| cuenta_id (FK) | |
| fecha_hora | timestamptz (generadas en hora local de cada país) |
| tipo | `cobro` (ingreso por ventas del comercio, la base del **TPV**), `transferencia_recibida`, `transferencia_enviada`, `pago_proveedor`, `retiro` |
| metodo | `tarjeta_debito`, `tarjeta_credito`, `qr`, `transferencia`, `atm` |
| monto | Siempre positivo, en la **moneda de la cuenta** |
| moneda | |
| estado | `aprobada`, `rechazada`, `revertida` (contracargo/devolución) |
| codigo_rechazo | Solo si rechazada |
| es_fraude | Confirmado por el equipo de riesgo. El fraude llega en **ráfagas**: muchos cobros con tarjeta extranjera en minutos, de madrugada |
| metadata | `jsonb` con llaves que **varían según el tipo**: `canal`, `marca`, `pais_emisor`, `cuotas`, `app_pagador`, `banco_contraparte` |

### `fintech.prestamos`
`prestamo_id`, `cliente_id`, `analista_id` (empleado de Riesgo que lo aprobó), `fecha_desembolso`,
`monto_principal` (moneda local), `moneda`, `tasa_interes_anual` (0.25 = 25%), `plazo_meses`, `proposito`,
`estado` (`vigente`, `liquidado`, `castigado` = más de 180 días de mora).

### `fintech.cuotas_prestamo`
PK (`prestamo_id`, `numero_cuota`): `fecha_vencimiento`, `monto_capital`, `monto_interes`, `monto_cuota` (sistema francés).

### `fintech.pagos_prestamo`
`pago_id`, `prestamo_id`, `numero_cuota`, `fecha_pago`, `monto_pagado`, `canal_pago`.
⚠️ Una cuota puede pagarse en **varios pagos parciales**, tarde o nunca. Con esto se calcula **DPD** (días de mora),
buckets 0/1-30/31-60/61-90/90+ y *roll rates*.

---

## `finanzas`

### `finanzas.facturas`
`factura_id`, `numero_factura` (`PAIS-AÑO-correlativo`), `cliente_id`, `concepto`
(`suscripcion` o `comision_transacciones`), `periodo` (mes facturado), `fecha_emision`, `fecha_vencimiento` (+15 días),
`moneda` (local), `subtotal`, `impuesto`, `total`, `estado` (`pagada`, `pendiente`, `vencida`, `anulada`).

- Suscripción: se factura el día 1 de cada mes el plan vigente ese día. Las altas y reactivaciones que empiezan a
  mitad de mes generan una factura **prorrateada** en su fecha de inicio.
- Comisión: el día 1 de cada mes se factura el % del plan sobre el TPV aprobado del mes anterior.

### `finanzas.cobros`
`cobro_id`, `factura_id`, `fecha_cobro`, `monto`, `metodo`. Puede haber varios cobros por factura (pagos parciales)
o ninguno → base para **aging de cuentas por cobrar**.

### `finanzas.presupuesto`
PK (`mes`, `codigo_pais`, `metrica`) + `valor_objetivo`. Métricas: `nuevos_clientes`, `mrr_usd`,
`gasto_marketing_usd`. Incluye meses futuros (oct–dic 2026) para forecast. Formato **largo** (ideal para practicar pivot).

---

## `raw` (capa cruda, todo es `text`)

### `raw.crm_contactos_export`
Exportación del CRM viejo. Problemas intencionales: duplicados, mayúsculas/espacios inconsistentes, emails `N/A` o vacíos,
teléfonos en 5 formatos, países escritos de 20 formas (`Mexico`, `MÉXICO`, `mx `…), fechas en varios formatos
(`2024-03-15`, `15/03/2024`, `03-15-2024 10:22`, `20240315`), montos como `$1,200.50`, `USD 1200`, `1.200,50`, `N/A`,
y etapas en español e inglés. El `id_contacto` apunta al `lead_id` (con prefijos `C-`, `c` o sin prefijo).

### `raw.eventos_pagos_api`
Webhooks del procesador de pagos de los últimos 30 días: `id_ingesta`, `event_id`, `tipo_evento`
(`transaccion.creada` / `.actualizada` / `.revertida`), `recibido_en`, `payload` (JSON **como texto**).
Problemas: **entregas duplicadas** (mismo `event_id`), **llegadas fuera de orden** y montos como string.
Es el caso clásico de deduplicación con `ROW_NUMBER()` y de "último estado conocido".

---

## Trampas conocidas (a propósito)
1. `tipos_cambio` sin fines de semana y sin USD.
2. Montos en distintas monedas: **nunca sumes montos de países distintos sin convertir**.
3. `timestamptz` en UTC contra fechas locales.
4. SCD2 con `fecha_fin` exclusiva.
5. NULLs en `industria`, `telefono` y `campana_id`.
6. Reactivaciones de clientes (huecos en suscripciones).
7. Fan-out: unir `clientes` con `transacciones` y con `facturas` en la misma consulta multiplica filas.
8. Plataformas de anuncios que sobre-reportan conversiones.
9. Sin índices secundarios (hasta el día 10).
