# Práctica SQL · PagaYa 🏦

Laboratorio para dominar SQL de nivel **Analytics Engineer / Data Analyst** con una empresa ficticia pero realista:
**PagaYa**, una fintech LATAM de pagos y préstamos para PYMEs con áreas de comercial, marketing, fintech, finanzas y RRHH.

Acompaña al curso *SQL TOTAL: Domina Bases de Datos de 0 a Avanzado en 12 Días* (Udemy), pero con problemas
de negocio reales en lugar de bases de películas.

---

## 🧰 Stack

| Capa | Herramienta | Uso |
|---|---|---|
| Motor principal | **PostgreSQL 17** (Docker) | Todos los ejercicios de los días 3–10 |
| Cliente | **DBeaver Community** | Escribir y ejecutar consultas, ver el diagrama ER |
| Motor analítico | **DuckDB** | Días 6–10 (`QUALIFY`, Parquet, dbt local) |
| Transformación | **dbt Core** (`dbt-postgres` / `dbt-duckdb`) | Días 7–10: staging → marts, tests, docs |
| Nube | **Snowflake** (trial) + dbt | Día 11 |
| Versionado | Git + GitHub | Portafolio |

---

## 🚀 Puesta en marcha

Requisitos: Docker Desktop, Python 3.10+ y un contenedor de **PostgreSQL 17** corriendo.
PagaYa vive como **una base más** dentro de ese servidor; no necesita un contenedor propio.

```powershell
# 0) Solo si aún no tienes un Postgres en Docker:
docker run -d --name dev_postgres -e POSTGRES_PASSWORD=postgres -e TZ=UTC -p 5432:5432 -v dev_postgres_data:/var/lib/postgresql/data postgres:17

# 1) Crear (o RESETEAR desde cero) la base pagaya: genera los CSV si faltan, crea tablas y carga (~1 min)
.\setup\cargar_pagaya.ps1                                   # contenedor por defecto: dev_postgres
.\setup\cargar_pagaya.ps1 -Contenedor otro_pg -Superusuario postgres

# macOS / Linux / Git Bash
./setup/cargar_pagaya.sh                  # mismos parámetros: [contenedor] [superusuario]
```

> 🤖 El contexto del proyecto para Claude Code (estado, convenciones y siguientes pasos) está en
> [`CLAUDE.md`](CLAUDE.md).

Los datos son determinísticos (semilla fija): `python setup/generar_datos.py` siempre produce los mismos CSV.

**Conexión (DBeaver o cualquier cliente):**

| Parámetro | Valor |
|---|---|
| Host | `localhost` |
| Puerto | `5432` |
| Base de datos | `pagaya` |
| Usuario / contraseña | `analista` / `analista123` |

**Comandos útiles:**

```powershell
.\setup\cargar_pagaya.ps1                                # resetear pagaya (las demás bases no se tocan)
docker exec -it dev_postgres psql -U analista -d pagaya  # consola psql
```

> Si rompes algo en los días de DDL/DML, basta con volver a ejecutar `cargar_pagaya.ps1`.

---

## 🗺️ Modelo de datos

7 esquemas y 28 tablas (~1.1 M filas, ~215 MB):

| Esquema | Tablas | Preguntas típicas |
|---|---|---|
| `comun` | paises, tipos_cambio | Conversión de monedas, calendario |
| `rrhh` | departamentos, empleados, historial_salarios, ausencias, evaluaciones | Rotación, headcount, organigrama, brecha salarial |
| `marketing` | canales, campanas, gasto_diario, leads, eventos_web | CAC, ROAS, funnel, atribución, sesiones |
| `comercial` | planes, clientes, suscripciones, oportunidades(+historial), cuotas_ventas | MRR, churn, cohortes, pipeline, cuota |
| `fintech` | cuentas, transacciones, prestamos, cuotas_prestamo, pagos_prestamo | TPV, fraude, mora (DPD), cartera |
| `finanzas` | facturas, cobros, presupuesto | Ingresos, aging de CxC, real vs. presupuesto |
| `raw` | crm_contactos_export, eventos_pagos_api | Limpieza, deduplicación, JSON |

📖 Detalle completo en [`docs/diccionario_datos.md`](docs/diccionario_datos.md) · Diagrama en [`docs/modelo_er.md`](docs/modelo_er.md)

**Reglas de oro de estos datos:**
- "Hoy" es **2026-09-30** → usa `comun.fecha_corte()` en lugar de `CURRENT_DATE`.
- `fecha_fin` en tablas históricas (SCD2) es **exclusiva**; `NULL` = vigente.
- Los montos están en moneda local; convierte a USD antes de sumar países distintos.

---

## 📅 Hoja de ruta

| Día | Tema del curso | Qué practicamos aquí | Estado |
|---|---|---|---|
| 1 | Introducción | Lectura guiada del modelo de PagaYa | ⬜ |
| 2 | Instalación | Docker + Postgres + DBeaver (este README) | ✅ |
| 3 | [Consultas básicas](dia03_consultas_basicas/) | SELECT, WHERE, NULL, agregaciones, GROUP BY/HAVING, `FILTER`, `ROLLUP`/`CUBE`, pivot condicional | 🟡 |
| 4 | JOINs | INNER/LEFT/RIGHT/FULL/CROSS, self join, semi/anti join (`EXISTS`), `LATERAL`, joins por rango, fan-out, set ops | ⬜ |
| 5 | Intermedias | Subconsultas, `CASE`, casteos, fechas y zonas horarias, `generate_series`, texto y regex, JSON, `DISTINCT ON` | ⬜ |
| 6 | Avanzadas ⭐ | CTEs (incl. recursivos), todas las window functions, frames, gaps & islands, sesionización, cohortes, funnels, dedup | ⬜ |
| 7 | Modelado | Normalización vs. dimensional (estrella), granularidad, SCD, diseño de marts con dbt | ⬜ |
| 8 | DDL / DML | CREATE/ALTER, constraints, `INSERT … ON CONFLICT`, `MERGE`, índices, roles y permisos | ⬜ |
| 9 | Programación | Funciones, procedimientos, transacciones, aislamiento, manejo de errores | ⬜ |
| 10 | Optimización | `EXPLAIN ANALYZE`, índices, sargabilidad, vistas y vistas materializadas, triggers, dbt incremental | ⬜ |
| 11 | Nube | Snowflake + dbt (alternativa: BigQuery) | ⬜ |
| 12 | Entrevistas | Simulacro de entrevista técnica | ⬜ |

---

## 📁 Estructura

```
practica-sql/
├── README.md
├── setup/                   # generador de datos, script de carga y SQL de creación
├── data/csv/                # CSVs generados (ignorados por git)
├── docs/                    # diccionario de datos y diagrama ER
├── utils/                   # comparar_resultados.sql y otras utilidades
└── diaXX_tema/              # (se irán creando)
    ├── README.md            # contexto de negocio + enunciados
    ├── ejercicios/          # .sql con el enunciado, listos para resolver
    └── soluciones/          # solución, alternativas y notas de rendimiento
```

## ✅ Cómo validar tus soluciones

Usa [`utils/comparar_resultados.sql`](utils/comparar_resultados.sql). Pega tu consulta y la solución, y la plantilla
verifica con `EXCEPT ALL` en ambas direcciones que devuelvan exactamente las mismas filas (incluyendo duplicados).

## 🔀 MySQL (curso) contra PostgreSQL (aquí)

| MySQL | PostgreSQL |
|---|---|
| `IFNULL(a, b)` | `COALESCE(a, b)` (estándar; también existe en MySQL) |
| `DATE_FORMAT(f, '%Y-%m')` | `TO_CHAR(f, 'YYYY-MM')` |
| `DATE_ADD(f, INTERVAL 1 DAY)` | `f + INTERVAL '1 day'` |
| `DATEDIFF(a, b)` | `a - b` (entre `date`, devuelve días) |
| `GROUP_CONCAT(x)` | `STRING_AGG(x, ',')` |
| `` `columna` `` | `"columna"` |
| `LIMIT 10, 5` | `LIMIT 5 OFFSET 10` |
| Comparación de texto sin distinguir mayúsculas | Distingue mayúsculas → `ILIKE` o `LOWER()` |
