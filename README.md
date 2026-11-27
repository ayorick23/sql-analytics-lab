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

Requisitos: Docker Desktop corriendo y Python 3.10+.

```powershell
# 1) Generar los datos (CSV en data/csv/, ~20 s). Son determinísticos: semilla fija.
python setup/generar_datos.py

# 2) Levantar Postgres. La PRIMERA vez crea las tablas y carga los datos (~1 min).
docker compose -f setup/docker-compose.yml up -d

# 3) Ver el progreso de la carga (Ctrl+C para salir)
docker logs -f pagaya_postgres
```

**Conexión (DBeaver o cualquier cliente):**

| Parámetro | Valor |
|---|---|
| Host | `localhost` |
| Puerto | `5432` |
| Base de datos | `pagaya` |
| Usuario / contraseña | `analista` / `analista123` |

**Comandos útiles:**

```powershell
docker compose -f setup/docker-compose.yml stop        # apagar (conserva los datos)
docker compose -f setup/docker-compose.yml start       # volver a encender
docker compose -f setup/docker-compose.yml down -v     # BORRAR todo (para recargar desde cero)
docker exec -it pagaya_postgres psql -U analista -d pagaya   # consola psql
```

> Si rompes algo en los días de DDL/DML, basta con `down -v` + `up -d` para volver al estado original.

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
| 3 | Consultas básicas | SELECT, WHERE, NULL, agregaciones, GROUP BY/HAVING, `FILTER`, `ROLLUP`/`CUBE`, pivot condicional | ⬜ |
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
├── setup/                   # generador de datos, docker-compose y SQL de carga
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
