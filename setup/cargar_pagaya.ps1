<#
.SYNOPSIS
    Crea (o RE-crea desde cero) la base de datos `pagaya` dentro de un contenedor
    de PostgreSQL existente, sin tocar las demás bases del servidor.

.DESCRIPTION
    1. Genera los CSV si no existen (setup/generar_datos.py).
    2. Crea el rol `analista` (si no existe) y recrea la base `pagaya`.
    3. Copia CSV y scripts al contenedor, crea tablas y carga datos con COPY.
    4. Limpia los archivos temporales del contenedor.

.EXAMPLE
    .\setup\cargar_pagaya.ps1
    .\setup\cargar_pagaya.ps1 -Contenedor mi_postgres -Superusuario postgres
#>
param(
    [string]$Contenedor   = "dev_postgres",
    [string]$Superusuario = "postgres"
)
# Los errores se detectan con $LASTEXITCODE: en Windows PowerShell 5.1, "Stop" convertiría
# en error cualquier mensaje informativo que docker/psql escriban en stderr.
$ErrorActionPreference = "Continue"

function Invoke-Paso([string]$descripcion, [scriptblock]$accion) {
    Write-Host "→ $descripcion" -ForegroundColor Cyan
    & $accion
    if ($LASTEXITCODE -ne 0) { throw "Falló: $descripcion (código $LASTEXITCODE)" }
}

$raiz = Split-Path -Parent $PSScriptRoot
$csv  = Join-Path $raiz "data\csv"
$sql  = Join-Path $PSScriptRoot "sql"

if (-not (Test-Path (Join-Path $csv "fintech.transacciones.csv"))) {
    Invoke-Paso "Generando datos (CSV)" { python (Join-Path $PSScriptRoot "generar_datos.py") }
}

Invoke-Paso "Verificando contenedor '$Contenedor'" {
    docker exec $Contenedor pg_isready -U $Superusuario | Out-Null
}

Invoke-Paso "Creando rol 'analista' y recreando la base 'pagaya'" {
    docker exec $Contenedor psql -U $Superusuario -d postgres -X -q -v ON_ERROR_STOP=1 `
        -c 'SET client_min_messages = warning;' `
        -c 'DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = ''analista'') THEN CREATE ROLE analista LOGIN PASSWORD ''analista123''; END IF; END $$;' `
        -c 'GRANT pg_read_server_files TO analista;' `
        -c 'DROP DATABASE IF EXISTS pagaya WITH (FORCE);' `
        -c 'CREATE DATABASE pagaya OWNER analista;' `
        -c "ALTER DATABASE pagaya SET timezone TO 'UTC';"
}

Invoke-Paso "Copiando CSV y scripts al contenedor" {
    docker exec -u root $Contenedor rm -rf /datos /tmp/pagaya_sql
    docker cp "$csv\." "${Contenedor}:/datos"
    docker cp "$sql\." "${Contenedor}:/tmp/pagaya_sql"
}

Invoke-Paso "Creando tablas y cargando datos (~1 min)" {
    docker exec $Contenedor psql -U analista -d pagaya -X -q -v ON_ERROR_STOP=1 `
        -f /tmp/pagaya_sql/01_esquemas_y_tablas.sql -f /tmp/pagaya_sql/02_cargar_datos.sql
}

Invoke-Paso "Limpiando temporales" {
    docker exec -u root $Contenedor rm -rf /datos /tmp/pagaya_sql
}

Write-Host "✅ Base 'pagaya' lista en '$Contenedor' (usuario analista / analista123)." -ForegroundColor Green
