# CLAUDE.md · Contexto del proyecto para Claude Code

Este archivo guarda el contexto de las sesiones anteriores para que cualquier sesión nueva, en cualquier
máquina, continúe donde quedamos. **Léelo completo antes de proponer nada.**
Actualiza la sección "Estado actual" al cerrar cada sesión.

## Qué es y para quién

- Laboratorio personal de SQL para llegar a nivel **Analytics Engineer (dbt) / Data Analyst**.
- El usuario es consultor de ingeniería y hace trabajo de ciencia de datos. Se postuló a un puesto de AE
  que usa dbt; este repo también es portafolio.
- Acompaña al curso de Udemy **"SQL TOTAL: Domina Bases de Datos de 0 a Avanzado en 12 Días"**. El curso
  usa MySQL y Workbench; aquí se practica en **PostgreSQL** y cada solución incluye su versión en MySQL.
- Idioma: **español** (código, comentarios, commits y documentación).

## Cómo quiere trabajar el usuario

- **Paso a paso.** Un día o tema a la vez. No generar todo de golpe ni adelantar días sin que lo pida.
- Datos de negocio realistas (comercial, marketing, finanzas, fintech, RRHH). Nada de Titanic ni películas.
- Formato por día: `diaXX_tema/README.md` (contexto de negocio y tabla de ejercicios), `ejercicios/` con
  enunciados y `soluciones/` con la consulta, el resultado esperado, las trampas, notas de rendimiento
  ("por qué esta forma es más óptima") y la versión MySQL.
- Cada enunciado trae un **resultado esperado** (número de filas o una cifra de control).
  **Todas las soluciones se ejecutan contra la base antes de entregarlas.** Ninguna cifra se inventa.
- Sugerir temas o funciones extra relevantes para AE (dbt, buenas prácticas, preguntas de entrevista).
- Nunca imprimir contraseñas en el chat; se leen de archivos de configuración.
- Commits con la identidad **personal** del usuario (ya configurada en el repo local; no cambiarla) y
  terminados con el trailer `Co-Authored-By` que indique Claude Code. Remoto: GitHub personal, `origin/main`.

## Stack

| Capa | Herramienta |
|---|---|
| Motor | PostgreSQL 17 en Docker. La base `pagaya` vive dentro de un servidor Postgres compartido. |
| Cliente | DBeaver (pgAdmin solo si hace falta el EXPLAIN visual) |
| Después | DuckDB (días 6–10), dbt Core con `dbt-postgres`/`dbt-duckdb` (días 7–10), Snowflake trial + dbt (día 11) |

## La base PagaYa

Fintech LATAM ficticia: pagos y préstamos para PYMEs en MX, GT, CO, SV, CR y PE.
Tiene 7 esquemas, 28 tablas y ~1.1 M filas.
- Detalle: `docs/diccionario_datos.md` (incluye las 9 trampas intencionales).
- Diagrama: `docs/modelo_er.md`.

- **Generación:** `setup/generar_datos.py` es determinístico (semilla 42; solo usa la biblioteca estándar
  de Python) y escribe en `data/csv/`, que git ignora.
- **Carga:**
  - Windows: `.\setup\cargar_pagaya.ps1`.
  - macOS/Linux: `./setup/cargar_pagaya.sh`.
  - Ambos recrean solo la base `pagaya` dentro del contenedor (por defecto `dev_postgres`) y crean el rol
    `analista` / `analista123`.
- **Reglas de los datos:**
  - "Hoy" = `comun.fecha_corte()` = 2026-09-30.
  - Los `timestamptz` están en UTC.
  - En las tablas SCD2, `fecha_fin` es **exclusiva** y NULL = vigente.
  - Los montos están en moneda local; para sumar países hay que convertir con `comun.tipos_cambio`, que
    no tiene filas de fin de semana ni de USD.
  - No hay índices secundarios a propósito: se crean el día 10.
- **Validar resultados:** `utils/comparar_resultados.sql` (EXCEPT ALL en ambos sentidos; no valida el orden).

### Puesta en marcha en una máquina nueva

```bash
docker run -d --name dev_postgres -e POSTGRES_PASSWORD=postgres -e TZ=UTC \
  -p 5432:5432 -v dev_postgres_data:/var/lib/postgresql/data postgres:17
./setup/cargar_pagaya.sh        # o .\setup\cargar_pagaya.ps1 en Windows
# Comprobación: debe devolver 2026-09-30 | 546255 | 4395 | UTC
docker exec dev_postgres psql -U analista -d pagaya -Atc \
  "select comun.fecha_corte(), (select count(*) from fintech.transacciones), (select count(*) from comercial.clientes), current_setting('TimeZone')"
```

## Hoja de ruta (curso → aquí)

| Día | Tema | Estado |
|---|---|---|
| 1 | Introducción: lectura del modelo | pendiente (opcional) |
| 2 | Instalación: Docker, Postgres y DBeaver | ✅ |
| 3 | Consultas básicas | 🟡 publicado; el usuario está resolviendo |
| 4 | JOINs: todos los tipos, self join, semi y anti join, LATERAL, joins por rango, fan-out, set ops | siguiente |
| 5 | Intermedias: subconsultas, CASE, casteos, fechas y zonas horarias, texto, regex, JSON, DISTINCT ON | |
| 6 | Avanzadas ⭐ (foco principal): CTEs (también recursivos), todas las window functions, gaps & islands, sesiones, cohortes, funnels | |
| 7 | Modelado: dimensional, granularidad, SCD, marts con dbt | |
| 8 | DDL/DML: constraints, ON CONFLICT, MERGE, índices, roles | |
| 9 | Programación: funciones, procedimientos, transacciones | |
| 10 | Optimización: EXPLAIN, índices, vistas y vistas materializadas, triggers, dbt incremental | |
| 11 | Nube: Snowflake + dbt | |
| 12 | Simulacro de entrevista técnica (formato por definir con el usuario) | |

## Estado actual (actualizado: 2026-11-27)

- **Día 3 entregado.** Hay 16 ejercicios en 6 bloques:
  - A: SELECT/WHERE
  - B: NULL
  - C: orden, límites y WITH TIES
  - D: agregaciones y HAVING
  - E: FILTER y pivot
  - F: ROLLUP, GROUPING SETS y el reto de MRR
- Las soluciones se verificaron contra la base.
- **Siguiente paso:**
  1. Revisar las consultas que el usuario traiga del día 3: corrección, estilo, rendimiento y diferencias
     con MySQL. Compararlas con `soluciones/`.
  2. Cuando lo pida, preparar el **día 4 (JOINs)** con el mismo formato. Ideas ya anotadas en las
     soluciones del día 3:
     - convertir montos a USD con `comun.tipos_cambio` (join por fecha y moneda, con huecos de fines de
       semana y una regla para USD);
     - fan-out al unir clientes, suscripciones y facturas;
     - anti-join (clientes sin transacciones).
- Ideas para días posteriores, ya mencionadas al usuario:
  - aging de CxC (día 5);
  - `NOT IN` con NULL (día 5);
  - RANK/DENSE_RANK y validar el orden con ROW_NUMBER (día 6);
  - keyset pagination y sargabilidad con EXPLAIN (día 10);
  - staging de `raw.crm_contactos_export` con dbt (día 7).
