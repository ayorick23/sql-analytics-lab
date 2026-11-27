# Modelo entidad-relación · PagaYa

> GitHub y VS Code (con la extensión *Markdown Preview Mermaid*) renderizan este diagrama.
> En DBeaver también puedes verlo: clic derecho sobre la BD → *View Diagram*.

```mermaid
erDiagram
    %% ---------- comun
    PAISES ||--o{ TIPOS_CAMBIO : "moneda"
    PAISES ||--o{ CLIENTES : ""
    PAISES ||--o{ EMPLEADOS : ""
    PAISES ||--o{ CAMPANAS : ""
    PAISES ||--o{ PRESUPUESTO : ""

    %% ---------- rrhh
    DEPARTAMENTOS ||--o{ EMPLEADOS : ""
    EMPLEADOS ||--o{ EMPLEADOS : "jefe_id"
    EMPLEADOS ||--o{ HISTORIAL_SALARIOS : ""
    EMPLEADOS ||--o{ AUSENCIAS : ""
    EMPLEADOS ||--o{ EVALUACIONES : "empleado / evaluador"

    %% ---------- marketing
    CANALES ||--o{ CAMPANAS : ""
    CAMPANAS ||--o{ GASTO_DIARIO : ""
    CANALES ||--o{ LEADS : ""
    CAMPANAS |o--o{ LEADS : ""
    LEADS }o..o{ EVENTOS_WEB : "visitante_id (sin FK)"

    %% ---------- comercial
    LEADS ||--o| CLIENTES : "lead_id"
    LEADS ||--o{ OPORTUNIDADES : ""
    EMPLEADOS ||--o{ OPORTUNIDADES : "ejecutivo"
    EMPLEADOS |o--o{ CLIENTES : "ejecutivo"
    EMPLEADOS ||--o{ CUOTAS_VENTAS : ""
    OPORTUNIDADES ||--|{ OPORTUNIDADES_HISTORIAL : ""
    OPORTUNIDADES |o--o| CLIENTES : "si se gana"
    PLANES ||--o{ SUSCRIPCIONES : ""
    CLIENTES ||--|{ SUSCRIPCIONES : ""
    CLIENTES |o--o{ EVENTOS_WEB : ""

    %% ---------- fintech
    CLIENTES ||--|{ CUENTAS : ""
    CUENTAS ||--o{ TRANSACCIONES : ""
    CLIENTES ||--o{ PRESTAMOS : ""
    EMPLEADOS ||--o{ PRESTAMOS : "analista"
    PRESTAMOS ||--|{ CUOTAS_PRESTAMO : ""
    CUOTAS_PRESTAMO ||--o{ PAGOS_PRESTAMO : ""

    %% ---------- finanzas
    CLIENTES ||--o{ FACTURAS : ""
    FACTURAS ||--o{ COBROS : ""
```

## Caminos de JOIN más usados

| Pregunta de negocio | Camino |
|---|---|
| ¿De qué canal vino este cliente? | `clientes → leads → canales` (y `→ campanas`) |
| CAC por canal | `gasto_diario → campanas → canales` contra `clientes → leads → canales` |
| TPV por cliente/país | `transacciones → cuentas → clientes` (+ `tipos_cambio` para USD) |
| MRR en una fecha | `suscripciones` vigentes en la fecha (`fecha_inicio <= d < fecha_fin`) |
| Mora de cartera | `prestamos → cuotas_prestamo ⟕ pagos_prestamo` |
| Cuentas por cobrar | `facturas ⟕ cobros` |
| Desempeño de ejecutivos | `empleados → oportunidades` contra `cuotas_ventas` |
| Funnel web → cliente | `eventos_web → leads (visitante_id) → clientes` |
