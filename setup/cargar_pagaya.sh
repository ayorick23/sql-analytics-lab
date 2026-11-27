#!/usr/bin/env bash
# Crea (o RE-crea desde cero) la base `pagaya` dentro de un contenedor de PostgreSQL existente,
# sin tocar las demás bases. Equivalente a cargar_pagaya.ps1 para macOS / Linux / Git Bash.
#   ./setup/cargar_pagaya.sh [contenedor] [superusuario]
set -euo pipefail
export MSYS_NO_PATHCONV=1   # Git Bash en Windows: no traducir rutas del contenedor

CONTENEDOR="${1:-dev_postgres}"
SUPERUSUARIO="${2:-postgres}"
DIR="$(cd "$(dirname "$0")" && pwd)"
RAIZ="$(dirname "$DIR")"
CSV="$RAIZ/data/csv"
paso() { printf '\033[36m→ %s\033[0m\n' "$1"; }
# Ruta del host para `docker cp` (en Git Bash hay que pasarla en formato Windows)
ruta_host() { if command -v cygpath >/dev/null 2>&1; then cygpath -w "$1"; else printf '%s' "$1"; fi; }

if [ ! -f "$CSV/fintech.transacciones.csv" ]; then
    paso "Generando datos (CSV)"
    python3 "$DIR/generar_datos.py" 2>/dev/null || python "$DIR/generar_datos.py"
fi

paso "Verificando contenedor '$CONTENEDOR'"
docker exec "$CONTENEDOR" pg_isready -U "$SUPERUSUARIO" >/dev/null

paso "Creando rol 'analista' y recreando la base 'pagaya'"
docker exec "$CONTENEDOR" psql -U "$SUPERUSUARIO" -d postgres -X -q -v ON_ERROR_STOP=1 \
    -c "SET client_min_messages = warning;" \
    -c "DO \$\$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'analista') THEN CREATE ROLE analista LOGIN PASSWORD 'analista123'; END IF; END \$\$;" \
    -c "GRANT pg_read_server_files TO analista;" \
    -c "DROP DATABASE IF EXISTS pagaya WITH (FORCE);" \
    -c "CREATE DATABASE pagaya OWNER analista;" \
    -c "ALTER DATABASE pagaya SET timezone TO 'UTC';"

paso "Copiando CSV y scripts al contenedor"
docker exec -u root "$CONTENEDOR" rm -rf /datos /tmp/pagaya_sql
docker cp "$(ruta_host "$CSV")/." "$CONTENEDOR:/datos"
docker cp "$(ruta_host "$DIR/sql")/." "$CONTENEDOR:/tmp/pagaya_sql"

paso "Creando tablas y cargando datos (~1 min)"
docker exec "$CONTENEDOR" psql -U analista -d pagaya -X -q -v ON_ERROR_STOP=1 \
    -f /tmp/pagaya_sql/01_esquemas_y_tablas.sql -f /tmp/pagaya_sql/02_cargar_datos.sql

paso "Limpiando temporales"
docker exec -u root "$CONTENEDOR" rm -rf /datos /tmp/pagaya_sql

printf "\033[32m✅ Base 'pagaya' lista en '%s' (usuario analista / analista123).\033[0m\n" "$CONTENEDOR"
