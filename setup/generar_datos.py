#!/usr/bin/env python3
"""
Generador de datos sintéticos de PagaYa
=======================================
Fintech LATAM de pagos y préstamos para PYMEs.

- Solo usa la librería estándar de Python (no requiere `pip install`).
- Es determinístico: la misma SEMILLA produce exactamente los mismos datos,
  por lo que los resultados de los ejercicios son reproducibles.
- Escribe un CSV por tabla en data/csv/<esquema>.<tabla>.csv; Postgres los carga
  con COPY al levantar el contenedor (ver setup/sql/).

Uso (desde la raíz del repo):
    python setup/generar_datos.py
"""
from __future__ import annotations

import csv
import json
import math
import random
import unicodedata
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Parámetros globales
# ---------------------------------------------------------------------------
SEMILLA = 42
FUNDACION = date(2022, 3, 1)       # fundación de la empresa (primeros empleados)
INICIO = date(2024, 1, 1)          # lanzamiento comercial (primeros clientes)
CORTE = date(2026, 9, 30)          # "hoy" para los datos: última fecha con información
LANZ_CREDITO = date(2024, 6, 1)    # lanzamiento del producto de crédito
NUEVO_PRECIO_BASICO = date(2025, 7, 1)

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "data" / "csv"

R = random.Random(SEMILLA)

# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def d_rand(a: date, b: date) -> date:
    return a + timedelta(days=R.randint(0, max(0, (b - a).days)))


def dias_mes(y: int, m: int) -> int:
    if m == 12:
        return 31
    return (date(y, m + 1, 1) - date(y, m, 1)).days


def sumar_meses(d: date, n: int) -> date:
    m = d.month - 1 + n
    y = d.year + m // 12
    m = m % 12 + 1
    return date(y, m, min(d.day, dias_mes(y, m)))


def primer_dia(d: date) -> date:
    return d.replace(day=1)


def ultimo_dia(d: date) -> date:
    return d.replace(day=dias_mes(d.year, d.month))


def meses(a: date, b: date):
    d = primer_dia(a)
    while d <= b:
        yield d
        d = sumar_meses(d, 1)


def dias(a: date, b: date):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


def poisson(lam: float) -> int:
    if lam <= 0:
        return 0
    if lam > 30:
        return max(0, int(round(R.gauss(lam, math.sqrt(lam)))))
    limite, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= R.random()
        if p <= limite:
            return k
        k += 1


def elegir(opciones: dict):
    return R.choices(list(opciones), weights=list(opciones.values()))[0]


def sin_acentos(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def slug(s: str) -> str:
    return "".join(c for c in sin_acentos(s).lower() if c.isalnum())


HORAS_NEGOCIO = {0: .3, 1: .2, 2: .1, 3: .1, 4: .1, 5: .3, 6: .8, 7: 2, 8: 4, 9: 6, 10: 7, 11: 8, 12: 10,
                 13: 10, 14: 7, 15: 6, 16: 6, 17: 7, 18: 9, 19: 9, 20: 7, 21: 4, 22: 2, 23: 1}
HORAS_OFICINA = {8: 4, 9: 8, 10: 9, 11: 9, 12: 6, 13: 5, 14: 8, 15: 8, 16: 7, 17: 5, 18: 3, 19: 2, 20: 1, 21: 1}


def dt_local(d: date, offset_h: int, horas=HORAS_NEGOCIO) -> datetime:
    h = elegir(horas)
    return datetime(d.year, d.month, d.day, h, R.randint(0, 59), R.randint(0, 59),
                    tzinfo=timezone(timedelta(hours=offset_h)))


def formatear(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    if isinstance(v, float):
        return f"{v:.2f}"
    return v


TABLAS: list[tuple[str, int]] = []


def escribir(nombre: str, columnas: list[str], filas):
    ruta = SALIDA / f"{nombre}.csv"
    n = 0
    with ruta.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(columnas)
        for fila in filas:
            w.writerow([formatear(v) for v in fila])
            n += 1
    TABLAS.append((nombre, n))


# ---------------------------------------------------------------------------
# Catálogos
# ---------------------------------------------------------------------------
PAISES = {
    "MX": dict(nombre="México", moneda="MXN", tz="America/Mexico_City", offset=-6, lanz=date(2024, 1, 1),
               peso=.30, tc=17.10, iva=.16, sufijo="S.A. de C.V.", lada="+52", tld="com.mx",
               ciudades={"Ciudad de México": .45, "Guadalajara": .2, "Monterrey": .2, "Puebla": .1, "Querétaro": .05}),
    "GT": dict(nombre="Guatemala", moneda="GTQ", tz="America/Guatemala", offset=-6, lanz=date(2024, 1, 1),
               peso=.18, tc=7.80, iva=.12, sufijo="S.A.", lada="+502", tld="com.gt",
               ciudades={"Ciudad de Guatemala": .6, "Mixco": .12, "Quetzaltenango": .12, "Antigua Guatemala": .08, "Escuintla": .08}),
    "CO": dict(nombre="Colombia", moneda="COP", tz="America/Bogota", offset=-5, lanz=date(2024, 4, 1),
               peso=.22, tc=3950.0, iva=.19, sufijo="S.A.S.", lada="+57", tld="com.co",
               ciudades={"Bogotá": .45, "Medellín": .25, "Cali": .15, "Barranquilla": .1, "Bucaramanga": .05}),
    "SV": dict(nombre="El Salvador", moneda="USD", tz="America/El_Salvador", offset=-6, lanz=date(2024, 7, 1),
               peso=.08, tc=1.0, iva=.13, sufijo="S.A. de C.V.", lada="+503", tld="com.sv",
               ciudades={"San Salvador": .6, "Santa Ana": .15, "San Miguel": .15, "La Libertad": .1}),
    "CR": dict(nombre="Costa Rica", moneda="CRC", tz="America/Costa_Rica", offset=-6, lanz=date(2025, 1, 1),
               peso=.10, tc=515.0, iva=.13, sufijo="S.R.L.", lada="+506", tld="cr",
               ciudades={"San José": .55, "Heredia": .15, "Alajuela": .15, "Cartago": .1, "Liberia": .05}),
    "PE": dict(nombre="Perú", moneda="PEN", tz="America/Lima", offset=-5, lanz=date(2025, 6, 1),
               peso=.12, tc=3.75, iva=.18, sufijo="S.A.C.", lada="+51", tld="pe",
               ciudades={"Lima": .7, "Arequipa": .12, "Trujillo": .1, "Cusco": .08}),
}

NOMBRES_F = ["María", "Ana", "Lucía", "Sofía", "Valentina", "Camila", "Daniela", "Gabriela", "Fernanda", "Andrea",
             "Paola", "Carolina", "Isabel", "Natalia", "Mariana", "Alejandra", "Ximena", "Rocío", "Beatriz", "Claudia",
             "Elena", "Jimena", "Karla", "Lorena", "Mónica", "Patricia", "Regina", "Silvia", "Teresa", "Verónica"]
NOMBRES_M = ["José", "Juan", "Luis", "Carlos", "Jorge", "Miguel", "Diego", "Andrés", "Fernando", "Ricardo",
             "Alejandro", "Javier", "Daniel", "Eduardo", "Manuel", "Pablo", "Sergio", "Roberto", "Óscar", "Héctor",
             "Raúl", "Gustavo", "Mauricio", "Rodrigo", "Emilio", "Iván", "Mario", "Esteban", "Julio", "Tomás"]
APELLIDOS = ["García", "Rodríguez", "Martínez", "López", "Hernández", "González", "Pérez", "Sánchez", "Ramírez",
             "Torres", "Flores", "Rivera", "Gómez", "Díaz", "Morales", "Castillo", "Ortiz", "Vásquez", "Jiménez",
             "Ruiz", "Mendoza", "Aguilar", "Castro", "Romero", "Herrera", "Medina", "Rojas", "Vargas", "Reyes",
             "Cruz", "Gutiérrez", "Chávez", "Ramos", "Méndez", "Álvarez", "Soto", "Contreras", "Silva", "Guzmán",
             "Estrada"]

# id, nombre, centro de costo, n_gerentes, n_contrataciones_ic, puestos, mult_salario, rotación anual
DEPTOS = [
    (1, "Dirección General", "CC-100", 0, 0, [], 1.0, 0.0),
    (2, "Ventas", "CC-200", 3, 70, ["Ejecutivo de Ventas"] * 3 + ["SDR"], 0.90, 0.26),
    (3, "Marketing", "CC-300", 2, 25, ["Especialista de Marketing", "Analista de Marketing", "Diseñador Gráfico"], 1.0, 0.18),
    (4, "Ingeniería", "CC-400", 5, 90, ["Ingeniero de Software"] * 4 + ["Ingeniero de Datos", "SRE"], 1.30, 0.15),
    (5, "Producto", "CC-450", 2, 18, ["Product Manager", "Diseñador UX"], 1.25, 0.14),
    (6, "Riesgo y Crédito", "CC-500", 2, 20, ["Analista de Riesgo"] * 2 + ["Científico de Datos"], 1.20, 0.13),
    (7, "Operaciones", "CC-600", 2, 25, ["Analista de Operaciones", "Especialista KYC"], 0.95, 0.20),
    (8, "Finanzas", "CC-700", 1, 12, ["Analista Financiero", "Contador"], 1.05, 0.12),
    (9, "Recursos Humanos", "CC-800", 1, 8, ["Generalista de RRHH", "Reclutador"], 0.95, 0.15),
    (10, "Atención al Cliente", "CC-900", 3, 70, ["Agente de Soporte"], 0.60, 0.35),
]
SALARIO_BASE = {"Junior": 1200, "Mid": 2000, "Senior": 3200, "Manager": 4800, "Director": 8000, "C-Level": 14000}
SALARIO_PAIS = {"MX": 1.10, "GT": 0.85, "CO": 1.00, "SV": 0.85, "CR": 1.05, "PE": 0.95}
PESO_PAIS_EMPLEADOS = {"GT": .40, "MX": .22, "CO": .18, "SV": .07, "CR": .07, "PE": .06}

CANALES = [
    (1, "google_ads", "Google Ads", "pago"),
    (2, "meta_ads", "Meta Ads", "pago"),
    (3, "linkedin_ads", "LinkedIn Ads", "pago"),
    (4, "tiktok_ads", "TikTok Ads", "pago"),
    (5, "organico", "Orgánico / SEO", "organico"),
    (6, "referido", "Programa de referidos", "organico"),
    (7, "email", "Email marketing", "propio"),
    (8, "eventos", "Eventos y ferias", "propio"),
    (9, "outbound", "Prospección de ventas (outbound)", "ventas"),
]
CANAL_COD = {c[0]: c[1] for c in CANALES}
PAGADOS = {
    1: dict(cpm=45, ctr=.035, cr=.060, desde=date(2024, 1, 1), abrev="GADS", n={0: .15, 1: .55, 2: .30}),
    2: dict(cpm=9, ctr=.011, cr=.030, desde=date(2024, 1, 1), abrev="META", n={0: .15, 1: .55, 2: .30}),
    3: dict(cpm=40, ctr=.005, cr=.040, desde=date(2024, 1, 1), abrev="LNKD", n={0: .40, 1: .50, 2: .10}),
    4: dict(cpm=6, ctr=.008, cr=.015, desde=date(2025, 1, 1), abrev="TTOK", n={0: .25, 1: .60, 2: .15}),
}
OBJETIVOS = {"adquisicion": (.60, 1.0, 1.0), "retargeting": (.25, 1.6, 1.2), "branding": (.15, .35, .7)}
MULT_MKT = {"MX": 1.5, "CO": 1.2, "GT": 1.0, "PE": 0.9, "CR": 0.8, "SV": 0.7}
CONV_SELF_SERVE = {1: .20, 2: .12, 4: .07, 5: .26, 6: .42, 7: .16}

PLANES = {1: ("Básico", .0290), 2: ("Pro", .0250), 3: ("Empresarial", .0190)}


def precio_lista(plan: int, f: date) -> float:
    if plan == 1:
        return 22.0 if f >= NUEVO_PRECIO_BASICO else 19.0
    return 49.0 if plan == 2 else 149.0


NEGOCIOS = {
    "retail": ["Tienda", "Abarrotería", "Distribuidora", "Minisúper", "Boutique"],
    "restaurantes": ["Restaurante", "Café", "Panadería", "Pizzería", "Taquería"],
    "servicios_profesionales": ["Consultora", "Despacho", "Estudio", "Agencia"],
    "salud": ["Clínica", "Farmacia", "Laboratorio", "Consultorio Dental"],
    "educacion": ["Academia", "Colegio", "Instituto"],
    "ecommerce": ["Tienda Online", "Market", "Shop"],
    "transporte": ["Transportes", "Logística", "Mensajería"],
    "manufactura": ["Industrias", "Manufacturas", "Talleres"],
}
PESO_INDUSTRIA = {"retail": .25, "restaurantes": .22, "servicios_profesionales": .13, "salud": .10,
                  "educacion": .07, "ecommerce": .10, "transporte": .07, "manufactura": .06}
TICKET_USD = {"retail": 25, "restaurantes": 14, "servicios_profesionales": 150, "salud": 55, "educacion": 80,
              "ecommerce": 38, "transporte": 90, "manufactura": 450}
COMPLEMENTOS = ["El Sol", "La Esperanza", "San José", "Del Valle", "Central", "Express", "Plus", "Los Andes",
                "El Progreso", "La Fe", "Maya", "Pacífico", "Del Norte", "La Estrella", "Santa Fe", "Las Flores",
                "Don Pepe", "La Económica", "Moderna", "Premium"]
BANCOS = ["Banco Metropolitano", "Banco del Istmo", "Banco Andino", "Caja Popular", "BancoUno", "Banco Agrícola Unido",
          "Financiera Regional"]

# ---------------------------------------------------------------------------
# 1. Tipos de cambio (solo días hábiles con publicación del proveedor)
# ---------------------------------------------------------------------------

def generar_tipos_cambio():
    filas, serie = [], {}
    feriados = {(1, 1), (5, 1), (12, 25), (9, 15)}
    for p in PAISES.values():
        if p["moneda"] == "USD":
            continue
        tasa = ultima = p["tc"]
        diaria = {}
        for d in dias(date(2022, 1, 1), CORTE):
            if d.weekday() < 5:
                tasa *= math.exp(R.gauss(0.00004, 0.0035))
                if d >= date(2023, 12, 1) and (d.month, d.day) not in feriados and R.random() > 0.01:
                    filas.append((d, p["moneda"], f"{tasa:.6f}"))
                    ultima = tasa
                elif d < date(2023, 12, 1):
                    ultima = tasa
            diaria[d] = ultima
        serie[p["moneda"]] = diaria
    filas.sort(key=lambda x: (x[0], x[1]))
    return filas, serie


# ---------------------------------------------------------------------------
# 2. Recursos humanos
# ---------------------------------------------------------------------------

def generar_rrhh():
    emps = []

    def pais_emp(f: date, por_mercado=False):
        disp = [c for c, p in PAISES.items() if p["lanz"] <= f + timedelta(days=90)] or ["GT", "MX"]
        return elegir({c: (PAISES[c]["peso"] if por_mercado else PESO_PAIS_EMPLEADOS[c]) for c in disp})

    def crear(depto, puesto, nivel, ingreso, jefe, pais):
        genero = elegir({"F": .47, "M": .51, "NB": .02})
        nombre = R.choice(NOMBRES_F if genero == "F" else NOMBRES_M if genero == "M" else NOMBRES_F + NOMBRES_M)
        if nivel in ("Director", "C-Level"):
            edad = R.randint(35, 55)
        elif nivel == "Manager":
            edad = R.randint(28, 50)
        else:
            edad = R.randint(21, 45)
        if depto in (7, 10):
            modalidad = elegir({"presencial": .60, "hibrido": .35, "remoto": .05})
        elif depto in (4, 5):
            modalidad = elegir({"remoto": .55, "hibrido": .40, "presencial": .05})
        else:
            modalidad = elegir({"hibrido": .55, "presencial": .30, "remoto": .15})
        e = dict(tmp=len(emps), nombre=nombre, apellido=f"{R.choice(APELLIDOS)} {R.choice(APELLIDOS)}",
                 genero=genero, nacimiento=ingreso - timedelta(days=edad * 365 + R.randint(0, 364)),
                 ingreso=ingreso, salida=None, motivo=None, depto=depto, puesto=puesto, nivel=nivel,
                 nivel_inicial=nivel, jefe=jefe, pais=pais, modalidad=modalidad)
        emps.append(e)
        return e

    ceo = crear(1, "CEO", "C-Level", FUNDACION, None, "GT")
    for dep_id, dep_nombre, _, n_ger, n_ic, puestos, _, rot in DEPTOS[1:]:
        director = crear(dep_id, f"Director(a) de {dep_nombre}", "Director",
                         d_rand(date(2022, 3, 15), date(2022, 9, 30)), ceo["tmp"], "GT" if R.random() < .7 else "MX")
        gerentes = []
        for i in range(n_ger):
            ingreso = d_rand(date(2022, 5, 1), date(2022, 12, 31)) if i == 0 else d_rand(date(2023, 1, 1), date(2025, 6, 30))
            gerentes.append(crear(dep_id, f"Gerente de {dep_nombre}", "Manager", ingreso, director["tmp"],
                                  pais_emp(ingreso, dep_id in (2, 10))))
        inicio_ic = date(2022, 10, 1)
        span = (CORTE - inicio_ic).days
        for _ in range(n_ic):
            ingreso = inicio_ic + timedelta(days=int(span * R.random() ** 0.75))
            posibles = [g for g in gerentes if g["ingreso"] <= ingreso]
            jefe = R.choice(posibles)["tmp"] if posibles else director["tmp"]
            e = crear(dep_id, R.choice(puestos), elegir({"Junior": .35, "Mid": .40, "Senior": .25}), ingreso, jefe,
                      pais_emp(ingreso, dep_id in (2, 10)))
            salida = ingreso + timedelta(days=max(20, int(R.expovariate(rot) * 365)))
            if salida < CORTE:
                e["salida"] = salida
                e["motivo"] = elegir({"renuncia": .65, "despido": .25, "fin_contrato": .10})

    # IDs en orden de contratación (como un número de empleado real)
    emps.sort(key=lambda e: (e["ingreso"], e["tmp"]))
    mapa = {e["tmp"]: i + 1 for i, e in enumerate(emps)}
    usados = set()
    for e in emps:
        e["id"] = mapa[e["tmp"]]
        e["jefe_id"] = mapa[e["jefe"]] if e["jefe"] is not None else None
        base = f"{slug(e['nombre'])}.{slug(e['apellido'].split()[0])}"
        email, k = base, 1
        while email in usados:
            k += 1
            email = f"{base}{k}"
        usados.add(email)
        e["email"] = f"{email}@pagaya.com"

    # Historial salarial (SCD tipo 2, fecha_fin exclusiva)
    mult_dep = {d[0]: d[6] for d in DEPTOS}
    siguiente = {"Junior": "Mid", "Mid": "Senior"}
    salarios = []
    for e in emps:
        nivel = e["nivel_inicial"]
        sal = SALARIO_BASE[nivel] * mult_dep[e["depto"]] * SALARIO_PAIS[e["pais"]] * R.uniform(.9, 1.1)
        if e["genero"] == "F":
            sal *= .96
        sal = round(sal / 10) * 10
        hist = [[e["ingreso"], sal, nivel, "contratacion"]]
        fin = e["salida"] or CORTE
        for y in range(e["ingreso"].year, CORTE.year + 1):
            for mes, tipo in ((4, "anual"), (10, "extra")):
                f = date(y, mes, 1)
                if f <= e["ingreso"] + timedelta(days=180) or f >= fin:
                    continue
                if tipo == "anual":
                    if siguiente.get(nivel) and R.random() < .14:
                        nivel, sal, motivo = siguiente[nivel], round(sal * R.uniform(1.12, 1.20) / 10) * 10, "promocion"
                    elif R.random() < .92:
                        sal, motivo = round(sal * R.uniform(1.02, 1.08) / 10) * 10, "ajuste_anual"
                    else:
                        continue
                else:
                    if siguiente.get(nivel) and R.random() < .05:
                        nivel, sal, motivo = siguiente[nivel], round(sal * R.uniform(1.12, 1.20) / 10) * 10, "promocion"
                    else:
                        continue
                hist.append([f, sal, nivel, motivo])
        e["nivel"] = nivel
        for i, (ini, s, niv, mot) in enumerate(hist):
            if i + 1 < len(hist):
                ffin = hist[i + 1][0]
            else:
                ffin = e["salida"] + timedelta(days=1) if e["salida"] else None
            salarios.append((e["id"], ini, ffin, float(s), niv, mot))

    # Ausencias
    ausencias = []
    for e in emps:
        a, b = max(e["ingreso"], INICIO), min(e["salida"] or CORTE, CORTE)
        if a >= b:
            continue
        ocupado = []
        frac_anios = (b - a).days / 365
        bloques = ([("vacaciones", 3, 8)] * poisson(2.2 * frac_anios)
                   + [("enfermedad", 1, 4)] * poisson(1.3 * frac_anios)
                   + [("permiso", 1, 1)] * poisson(0.8 * frac_anios))
        for tipo, mn, mx in bloques:
            ini = d_rand(a, b)
            while ini.weekday() >= 5:
                ini += timedelta(days=1)
            fin = ini + timedelta(days=R.randint(mn, mx) - 1)
            if fin > b or any(not (fin < o1 or ini > o2) for o1, o2 in ocupado):
                continue
            ocupado.append((ini, fin))
            ausencias.append([e["id"], tipo, ini, fin, "rechazada" if R.random() < .04 else "aprobada"])
    ausencias.sort(key=lambda x: (x[2], x[0]))
    ausencias = [(i + 1, *x) for i, x in enumerate(ausencias)]

    # Evaluaciones de desempeño semestrales
    evaluaciones = []
    periodos = [(f"{y}-S{s}", date(y, 6, 30) if s == 1 else date(y, 12, 31))
                for y in (2024, 2025, 2026) for s in (1, 2) if date(y, 6, 30) <= CORTE and not (y == 2026 and s == 2)]
    for per, fin_per in periodos:
        for e in emps:
            if e["jefe_id"] is None or e["ingreso"] > fin_per - timedelta(days=90):
                continue
            if e["salida"] and e["salida"] <= fin_per:
                continue
            fecha_eval = fin_per + timedelta(days=R.randint(10, 30))
            evaluaciones.append([e["id"], per, elegir({1: .03, 2: .12, 3: .45, 4: .30, 5: .10}), e["jefe_id"], fecha_eval])
    evaluaciones = [(i + 1, *x) for i, x in enumerate(evaluaciones)]
    return emps, salarios, ausencias, evaluaciones


def activo_en(e, f: date) -> bool:
    return e["ingreso"] <= f and (e["salida"] is None or e["salida"] >= f)


# ---------------------------------------------------------------------------
# 3. Marketing: campañas, gasto y leads
# ---------------------------------------------------------------------------

def trimestres(a: date, b: date):
    d = date(a.year, 3 * ((a.month - 1) // 3) + 1, 1)
    while d <= b:
        yield d
        d = sumar_meses(d, 3)


def factor_crecimiento(f: date) -> float:
    return 0.6 + 1.2 * (f - INICIO).days / (CORTE - INICIO).days


def nuevo_lead(fecha_hora, pais, canal, campana=None, obj_mult=1.0):
    if canal in (3, 8, 9):
        tamano = elegir({"micro": .20, "pequena": .45, "mediana": .35})
    else:
        tamano = elegir({"micro": .60, "pequena": .30, "mediana": .10})
    industria = elegir(PESO_INDUSTRIA)
    comercial = f"{R.choice(NEGOCIOS[industria])} {R.choice(COMPLEMENTOS + APELLIDOS)}"
    genero = R.random()
    nombre = R.choice(NOMBRES_F if genero < .5 else NOMBRES_M)
    apellido = R.choice(APELLIDOS)
    if R.random() < .55:
        dominio = elegir({"gmail.com": .6, "hotmail.com": .2, "outlook.com": .12, "yahoo.com": .08})
    else:
        dominio = f"{slug(comercial)[:18]}.{PAISES[pais]['tld']}"
    sep = R.choice([".", "_", ""])
    sufijo = str(R.randint(1, 99)) if R.random() < .35 else ""
    email = f"{slug(nombre)}{sep}{slug(apellido)}{sufijo}@{dominio}"
    return dict(fecha=fecha_hora, pais=pais, canal=canal, campana=campana, obj_mult=obj_mult, tamano=tamano,
                industria=industria, comercial=comercial, contacto=f"{nombre} {apellido}", email=email)


def generar_marketing():
    campanas = []
    for pais, p in PAISES.items():
        for q in trimestres(INICIO, CORTE):
            q_fin = sumar_meses(q, 3) - timedelta(days=1)
            if p["lanz"] > q_fin:
                continue
            for canal, cfg in PAGADOS.items():
                if cfg["desde"] > q_fin:
                    continue
                for k in range(elegir(cfg["n"])):
                    obj = elegir({o: v[0] for o, v in OBJETIVOS.items()})
                    ini = max(q, p["lanz"], cfg["desde"]) + timedelta(days=R.randint(0, 35))
                    if ini > CORTE:
                        continue
                    dur = R.randint(21, 90)
                    presupuesto = round(R.uniform(600, 3500) * MULT_MKT[pais] * dur / 60, 2)
                    campanas.append(dict(pais=pais, canal=canal, objetivo=obj, ini=ini,
                                         fin=ini + timedelta(days=dur - 1), dur=dur, presupuesto=presupuesto,
                                         nombre=f"{pais}_{cfg['abrev']}_{q.year}Q{(q.month - 1) // 3 + 1}_{obj}_{k + 1}"))
    campanas.sort(key=lambda c: (c["ini"], c["pais"], c["canal"], c["nombre"]))
    for i, c in enumerate(campanas):
        c["id"] = i + 1
        c["estado"] = "finalizada" if c["fin"] < CORTE else "activa"

    gasto, leads = [], []
    for c in campanas:
        cfg = PAGADOS[c["canal"]]
        _, mult_ctr, mult_cr = OBJETIVOS[c["objetivo"]]
        for d in dias(c["ini"], min(c["fin"], CORTE)):
            if R.random() < .05:
                continue  # día sin entrega de anuncios
            g = c["presupuesto"] / c["dur"] * R.uniform(.6, 1.4)
            imp = int(g / cfg["cpm"] * 1000 * R.uniform(.85, 1.15))
            clics = int(imp * cfg["ctr"] * mult_ctr * R.uniform(.7, 1.3))
            n = poisson(clics * cfg["cr"] * mult_cr)
            gasto.append((d, c["id"], imp, clics, int(n * R.uniform(1.0, 1.45)), round(g, 2)))
            for _ in range(n):
                leads.append(nuevo_lead(dt_local(d, PAISES[c["pais"]]["offset"]), c["pais"], c["canal"],
                                        c, mult_cr))

    for pais, p in PAISES.items():
        for d in dias(max(INICIO, p["lanz"]), CORTE):
            m = p["peso"] / .30 * factor_crecimiento(d)
            off = p["offset"]
            for canal, tasa in ((5, 1.3), (6, .35), (7, .25)):
                if canal == 7 and d < date(2024, 3, 1):
                    continue
                for _ in range(poisson(tasa * m)):
                    leads.append(nuevo_lead(dt_local(d, off), pais, canal))
            if d.weekday() < 5:
                for _ in range(poisson(.5 * m)):
                    leads.append(nuevo_lead(dt_local(d, off, HORAS_OFICINA), pais, 9))
        for q in trimestres(max(INICIO, p["lanz"]), CORTE):
            if R.random() < .8:
                d = d_rand(q, min(sumar_meses(q, 3) - timedelta(days=1), CORTE))
                m = p["peso"] / .30 * factor_crecimiento(d)
                for _ in range(poisson(20 * m)):
                    leads.append(nuevo_lead(dt_local(d, p["offset"], HORAS_OFICINA), pais, 8))

    leads.sort(key=lambda l: l["fecha"])
    for i, l in enumerate(leads):
        l["id"] = i + 1
        l["visitante"] = f"v_{R.getrandbits(48):012x}" if l["canal"] not in (8, 9) else None
    return campanas, gasto, leads


# ---------------------------------------------------------------------------
# 4. Comercial: oportunidades, clientes y suscripciones
# ---------------------------------------------------------------------------
ETAPAS = ["prospecto", "calificada", "propuesta", "negociacion"]


def generar_comercial(leads, emps):
    ejecutivos = [e for e in emps if e["puesto"] == "Ejecutivo de Ventas"]

    def elegir_ejecutivo(pais, f):
        cand = [e for e in ejecutivos if activo_en(e, f) and e["pais"] == pais] or \
               [e for e in ejecutivos if activo_en(e, f)]
        return R.choice(cand) if cand else None

    opps, pendientes = [], []
    for l in leads:
        f_lead = l["fecha"].date()
        sales_led = l["canal"] in (3, 8, 9) or (l["tamano"] == "mediana" and R.random() < .5)
        if sales_led:
            f0 = f_lead + timedelta(days=R.randint(1, 7))
            if f0 > CORTE:
                continue
            ej = elegir_ejecutivo(l["pais"], f0)
            if ej is None or R.random() < .08:
                continue  # el lead nunca fue trabajado
            plan = elegir({2: .45, 3: .55})
            desc = R.choice([0, 0, 0, .05, .10, .15, .20]) if plan == 3 else R.choice([0, 0, .05, .10])
            monto = round(precio_lista(plan, f0) * (1 - desc), 2)
            hist, t, idx, final = [("prospecto", f0)], f0, 0, None
            p_ganar = .50 + {"Junior": 0, "Mid": .07, "Senior": .14}[ej["nivel"]]
            while final is None:
                if idx < 3:
                    t += timedelta(days=R.randint(2, 15))
                    if R.random() < (.72, .72, .78)[idx]:
                        idx += 1
                        hist.append((ETAPAS[idx], t))
                    else:
                        final = "perdida"
                        hist.append((final, t))
                else:
                    t += timedelta(days=R.randint(3, 25))
                    final = "ganada" if R.random() < p_ganar else "perdida"
                    hist.append((final, t))
            hist = [h for h in hist if h[1] <= CORTE]
            etapa = hist[-1][0]
            cerrada = etapa in ("ganada", "perdida")
            o = dict(lead=l, ej=ej, plan=plan, monto=monto, hist=hist, etapa=etapa, creacion=f0,
                     cierre=hist[-1][1] if cerrada else None, cliente=None,
                     motivo=elegir({"precio": .30, "eligio_competencia": .25, "sin_respuesta": .25,
                                    "no_califica": .10, "timing": .10}) if etapa == "perdida" else None)
            opps.append(o)
            if etapa == "ganada":
                reg = o["cierre"] + timedelta(days=R.randint(0, 5))
                if reg <= CORTE:
                    pendientes.append(dict(lead=l, registro=dt_local(reg, PAISES[l["pais"]]["offset"], HORAS_OFICINA),
                                           plan=plan, precio=monto, ejecutivo=ej["id"], opp=o))
        else:
            p = CONV_SELF_SERVE[l["canal"]] * l["obj_mult"] * {"micro": .9, "pequena": 1.1, "mediana": 1.2}[l["tamano"]]
            if R.random() < p:
                reg = l["fecha"] + timedelta(days=R.uniform(.02, 20))
                if reg.date() <= CORTE:
                    plan = elegir({1: .62, 2: .33, 3: .05})
                    pendientes.append(dict(lead=l, registro=reg.replace(microsecond=0), plan=plan,
                                           precio=precio_lista(plan, reg.date()), ejecutivo=None, opp=None))

    pendientes.sort(key=lambda c: c["registro"])
    clientes = []
    for i, c in enumerate(pendientes):
        l = c["lead"]
        p = PAISES[l["pais"]]
        c.update(id=i + 1, pais=l["pais"], tamano=l["tamano"], industria=l["industria"],
                 comercial=l["comercial"], razon=f"{l['comercial']} {p['sufijo']}",
                 ciudad=elegir(p["ciudades"]), email=l["email"],
                 telefono=None if R.random() < .12 else f"{p['lada']} {R.randint(20000000, 99999999)}",
                 industria_publica=None if R.random() < .06 else l["industria"],
                 mult_tx=R.lognormvariate(0, .6))
        if c["opp"] is not None:
            c["opp"]["cliente"] = c["id"]
        clientes.append(c)

    opps.sort(key=lambda o: (o["creacion"], o["lead"]["id"]))
    for i, o in enumerate(opps):
        o["id"] = i + 1

    # Suscripciones (SCD tipo 2: fecha_fin exclusiva, NULL = vigente)
    churn = {1: .045, 2: .025, 3: .012}
    up = {1: .030, 2: .012, 3: 0}
    down = {1: 0, 2: .012, 3: .015}
    f_tam = {"micro": 1.15, "pequena": 1.0, "mediana": .8}
    subs = []
    for c in clientes:
        c["subs"] = []
        plan, ini, precio, tipo = c["plan"], c["registro"].date(), c["precio"], "alta"
        cur = ini
        while True:
            nxt = sumar_meses(cur, 1)
            if nxt > CORTE:
                c["subs"].append(dict(plan=plan, ini=ini, fin=None, precio=precio, tipo=tipo, motivo=None))
                break
            r = R.random()
            pc = churn[plan] * f_tam[c["tamano"]]
            if r < pc:
                c["subs"].append(dict(plan=plan, ini=ini, fin=nxt, precio=precio, tipo=tipo,
                                      motivo=elegir({"precio": .3, "cerro_negocio": .2, "competencia": .2,
                                                     "mala_experiencia": .15, "otro": .15})))
                if R.random() < .15:
                    re = sumar_meses(nxt, R.randint(1, 8)) + timedelta(days=R.randint(0, 20))
                    if re <= CORTE:
                        plan = 1 if R.random() < .6 else plan
                        ini, cur, precio, tipo = re, re, precio_lista(plan, re), "reactivacion"
                        continue
                break
            elif r < pc + up[plan] or r < pc + up[plan] + down[plan]:
                nuevo = plan + 1 if r < pc + up[plan] else plan - 1
                c["subs"].append(dict(plan=plan, ini=ini, fin=nxt, precio=precio, tipo=tipo, motivo=None))
                tipo = "upgrade" if nuevo > plan else "downgrade"
                plan, ini, precio = nuevo, nxt, precio_lista(nuevo, nxt)
            cur = nxt
        ult = c["subs"][-1]
        c["estado"] = "activo" if ult["fin"] is None else "churn"
        c["baja"] = ult["fin"]
        c["intervalos"] = [(s["ini"], s["fin"] or CORTE + timedelta(days=1)) for s in c["subs"]]
        for s in c["subs"]:
            subs.append([c["id"], s["plan"], s["ini"], s["fin"], s["precio"], s["tipo"], s["motivo"]])
    subs.sort(key=lambda s: (s[2], s[0]))
    subs = [(i + 1, *s) for i, s in enumerate(subs)]
    return clientes, opps, subs


def suscripcion_en(c, f: date):
    for s in c["subs"]:
        if s["ini"] <= f and (s["fin"] is None or f < s["fin"]):
            return s
    return None


# ---------------------------------------------------------------------------
# 5. Fintech: cuentas, transacciones (con fraude), préstamos
# ---------------------------------------------------------------------------
TEMPORADA = {1: .85, 2: .90, 3: 1, 4: 1, 5: 1.02, 6: 1, 7: 1.03, 8: 1, 9: .98, 10: 1.02, 11: 1.15, 12: 1.35}
BASE_TX = {"micro": 4, "pequena": 10, "mediana": 25}


def generar_fintech(clientes, tc):
    cuentas = []
    for c in clientes:
        p = PAISES[c["pais"]]
        ap = min(c["registro"].date() + timedelta(days=R.randint(0, 2)), CORTE)
        cierre = None
        if c["estado"] == "churn":
            fc = c["baja"] + timedelta(days=R.randint(0, 45))
            cierre = fc if fc <= CORTE else None
        cuentas.append(dict(cliente=c, moneda=p["moneda"], ap=ap, cierre=cierre))
        if p["moneda"] != "USD" and R.random() < .15:
            ap2 = c["registro"].date() + timedelta(days=R.randint(10, 200))
            if ap2 <= CORTE and (cierre is None or ap2 < cierre):
                cuentas.append(dict(cliente=c, moneda="USD", ap=ap2, cierre=cierre))
    cuentas.sort(key=lambda a: (a["ap"], a["cliente"]["id"], a["moneda"]))
    filas_cuentas = []
    for i, a in enumerate(cuentas):
        a["id"] = i + 1
        estado = "cerrada" if a["cierre"] else ("bloqueada" if R.random() < .004 else "activa")
        filas_cuentas.append((a["id"], a["cliente"]["id"], f"{a['cliente']['pais']}{R.randint(10**9, 10**10 - 1)}",
                              a["moneda"], a["ap"], a["cierre"], estado))

    txs = []
    tpv = defaultdict(float)            # (cliente_id, mes) -> TPV en moneda local
    primera_tx = {}
    foraneos = ["US", "BR", "ES", "NG", "CN"]

    def metadata(tipo, metodo, pais, fraude=False):
        if tipo == "cobro":
            m = {"canal": "link_pago" if fraude else elegir({"pos": .55, "app": .25, "link_pago": .20})}
            if metodo.startswith("tarjeta"):
                m["marca"] = elegir({"visa": .55, "mastercard": .38, "amex": .07})
                m["pais_emisor"] = R.choice(foraneos) if fraude or R.random() < .03 else pais
                if metodo == "tarjeta_credito" and R.random() < .15:
                    m["cuotas"] = R.choice([3, 6, 12])
            else:
                m = {"canal": "qr", "app_pagador": elegir({"PagaYa": .4, "banca_movil": .6})}
            return m
        if tipo == "retiro":
            return {"canal": "atm"}
        return {"banco_contraparte": R.choice(BANCOS)}

    for a in cuentas:
        c = a["cliente"]
        p = PAISES[c["pais"]]
        fin_cta = a["cierre"] or CORTE
        for mes in meses(a["ap"], fin_cta):
            dias_act = [d for d in dias(max(mes, a["ap"]), min(ultimo_dia(mes), fin_cta))
                        if any(i0 <= d < i1 for i0, i1 in c["intervalos"])]
            if not dias_act:
                continue
            lam = BASE_TX[c["tamano"]] * c["mult_tx"] * TEMPORADA[mes.month] * len(dias_act) / 30
            if a["moneda"] == "USD" and p["moneda"] != "USD":
                lam *= .25
            for _ in range(poisson(lam)):
                d = R.choice(dias_act)
                tipo = elegir({"cobro": .70, "transferencia_recibida": .08, "transferencia_enviada": .10,
                               "pago_proveedor": .08, "retiro": .04})
                if tipo == "cobro":
                    metodo = elegir({"tarjeta_debito": .40, "tarjeta_credito": .35, "qr": .25})
                    estado = elegir({"aprobada": .935, "rechazada": .055, "revertida": .01})
                    mult = R.lognormvariate(0, .7)
                elif tipo == "retiro":
                    metodo, estado, mult = "atm", elegir({"aprobada": .97, "rechazada": .03}), 5 * R.lognormvariate(0, .5)
                else:
                    metodo, estado, mult = "transferencia", elegir({"aprobada": .97, "rechazada": .03}), 7 * R.lognormvariate(0, .8)
                tasa = 1.0 if a["moneda"] == "USD" else tc(a["moneda"], d)
                monto = round(TICKET_USD[c["industria"]] * mult * tasa, 2)
                codigo = None
                if estado == "rechazada":
                    codigo = elegir({"fondos_insuficientes": .45, "tarjeta_vencida": .15, "limite_excedido": .15,
                                     "sospecha_fraude": .10, "error_emisor": .15}) if metodo.startswith("tarjeta") \
                        else elegir({"fondos_insuficientes": .7, "error_sistema": .3})
                fh = dt_local(d, p["offset"])
                txs.append([fh, a["id"], tipo, metodo, monto, a["moneda"], estado, codigo, False,
                            metadata(tipo, metodo, c["pais"]), c["id"]])

    # Ráfagas de fraude: muchas compras con tarjeta extranjera en pocos minutos, de madrugada
    candidatos = [t for t in txs if t[2] == "cobro" and t[3] == "tarjeta_credito"]
    cuentas_por_id = {a["id"]: a for a in cuentas}
    for base in R.sample(candidatos, min(140, len(candidatos))):
        a = cuentas_por_id[base[1]]
        c = a["cliente"]
        d = base[0].date()
        t = datetime(d.year, d.month, d.day, R.randint(0, 4), R.randint(0, 59), R.randint(0, 59), tzinfo=base[0].tzinfo)
        tasa = 1.0 if a["moneda"] == "USD" else tc(a["moneda"], d)
        for k in range(R.randint(4, 14)):
            t += timedelta(seconds=R.randint(40, 360))
            if k > 3 and R.random() < .4:
                estado, codigo = "rechazada", "sospecha_fraude"
            else:
                estado, codigo = ("revertida" if R.random() < .3 else "aprobada"), None
            txs.append([t, a["id"], "cobro", "tarjeta_credito", round(TICKET_USD[c["industria"]] * R.uniform(2, 6) * tasa, 2),
                        a["moneda"], estado, codigo, True, metadata("cobro", "tarjeta_credito", c["pais"], True), c["id"]])

    txs.sort(key=lambda t: (t[0], t[1]))
    filas_tx = []
    for i, t in enumerate(txs):
        tid = i + 1
        t.append(tid)
        fh, cta, tipo, metodo, monto, moneda, estado, codigo, fraude, meta, cid = t[:11]
        filas_tx.append((tid, cta, fh, tipo, metodo, monto, moneda, estado, codigo, fraude,
                         json.dumps(meta, ensure_ascii=False)))
        if tipo == "cobro" and estado == "aprobada":
            local = PAISES[cuentas_por_id[cta]["cliente"]["pais"]]["moneda"]
            conv = monto if moneda == local else monto * tc(local, fh.date())
            tpv[(cid, primer_dia(fh.date()))] += conv
            if cid not in primera_tx:
                primera_tx[cid] = fh
    return filas_cuentas, filas_tx, txs, tpv, primera_tx


def generar_prestamos(clientes, emps, tc):
    analistas = [e for e in emps if e["puesto"] == "Analista de Riesgo"]
    gerentes_riesgo = [e for e in emps if e["depto"] == 6 and e["nivel"] in ("Manager", "Director")]
    prestamos = []
    for c in clientes:
        f = max(c["registro"].date() + timedelta(days=120), LANZ_CREDITO)
        p = PAISES[c["pais"]]
        while f <= CORTE - timedelta(days=10):
            s = suscripcion_en(c, f)
            if s and R.random() < .02 * {1: .5, 2: 1.2, 3: 1.5}[s["plan"]]:
                d = f + timedelta(days=R.randint(0, 27))
                if d > CORTE:
                    break
                usd = {"micro": R.uniform(500, 3000), "pequena": R.uniform(2000, 10000),
                       "mediana": R.uniform(8000, 40000)}[c["tamano"]]
                paso = {"COP": 100000, "CRC": 10000}.get(p["moneda"], 100)
                principal = float(max(paso, round(usd * tc(p["moneda"], d) / paso) * paso))
                tasa = round(R.uniform(.18, .30) + {"micro": .08, "pequena": .03, "mediana": 0}[c["tamano"]], 4)
                plazo = R.choice([6, 12, 12, 18, 24])
                perfil = elegir({"moroso": {"micro": .13, "pequena": .08, "mediana": .05}[c["tamano"]],
                                 "irregular": .20, "puntual": .70})
                cand = [e for e in analistas if activo_en(e, d)] or [e for e in gerentes_riesgo if activo_en(e, d)]
                prestamos.append(dict(cliente=c, fecha=d, principal=principal, moneda=p["moneda"], tasa=tasa,
                                      plazo=plazo, perfil=perfil, analista=R.choice(cand)["id"],
                                      proposito=elegir({"capital_trabajo": .45, "inventario": .30, "equipo": .15,
                                                        "expansion": .10})))
                if perfil == "moroso":
                    break
                f = sumar_meses(d, plazo + 1)
            else:
                f = sumar_meses(f, 1)
    prestamos.sort(key=lambda x: (x["fecha"], x["cliente"]["id"]))

    filas_p, filas_c, pagos = [], [], []
    for i, pr in enumerate(prestamos):
        pid = i + 1
        r = pr["tasa"] / 12
        n = pr["plazo"]
        cuota = round(pr["principal"] * r / (1 - (1 + r) ** -n), 2)
        saldo = pr["principal"]
        cuotas = []
        for k in range(1, n + 1):
            interes = round(saldo * r, 2)
            capital = round(saldo, 2) if k == n else round(cuota - interes, 2)
            saldo = round(saldo - capital, 2)
            cuotas.append((pid, k, sumar_meses(pr["fecha"], k), capital, interes, round(capital + interes, 2)))
        filas_c.extend(cuotas)

        pagado = defaultdict(float)
        corte_pago = R.randint(1, max(1, n // 2)) if pr["perfil"] == "moroso" else n + 1
        ultimo = pr["fecha"]
        for (_, k, venc, _, _, monto) in cuotas:
            if k > corte_pago:
                break
            if pr["perfil"] == "puntual":
                atraso = R.randint(-5, 2)
            else:
                atraso = elegir({R.randint(0, 5): .5, R.randint(6, 30): .35, R.randint(31, 75): .15})
            fp = max(venc + timedelta(days=atraso), ultimo)
            canal = elegir({"debito_automatico": .6, "transferencia": .3, "ventanilla": .1}) \
                if pr["perfil"] == "puntual" else elegir({"debito_automatico": .2, "transferencia": .55, "ventanilla": .25})
            if k == corte_pago:          # el moroso hace un último pago parcial (o ninguno)
                if R.random() < .4 and fp <= CORTE:
                    parcial = round(monto * R.uniform(.2, .6), 2)
                    pagos.append((pid, k, fp, parcial, canal))
                    pagado[k] += parcial
                break
            if pr["perfil"] != "puntual" and R.random() < .25:
                p1 = round(monto * .6, 2)
                fp2 = fp + timedelta(days=R.randint(3, 20))
                for fecha, m in ((fp, p1), (fp2, round(monto - p1, 2))):
                    if fecha <= CORTE:
                        pagos.append((pid, k, fecha, m, canal))
                        pagado[k] += m
                ultimo = fp2
            else:
                if fp <= CORTE:
                    pagos.append((pid, k, fp, monto, canal))
                    pagado[k] += monto
                ultimo = fp

        pagadas = [c for c in cuotas if pagado[c[1]] >= c[5] - .01]
        vencidas_impagas = [c for c in cuotas if pagado[c[1]] < c[5] - .01 and c[2] < CORTE]
        if len(pagadas) == n:
            estado = "liquidado"
        elif any((CORTE - c[2]).days > 180 for c in vencidas_impagas):
            estado = "castigado"
        else:
            estado = "vigente"
        filas_p.append((pid, pr["cliente"]["id"], pr["analista"], pr["fecha"], pr["principal"], pr["moneda"],
                        f"{pr['tasa']:.4f}", n, pr["proposito"], estado))

    pagos.sort(key=lambda x: (x[2], x[0], x[1]))
    filas_pagos = [(i + 1, *x) for i, x in enumerate(pagos)]
    return filas_p, filas_c, filas_pagos


# ---------------------------------------------------------------------------
# 6. Finanzas: facturas, cobros, presupuesto
# ---------------------------------------------------------------------------

def generar_finanzas(clientes, tpv, tc, campanas, gasto):
    facturas = []
    por_id = {c["id"]: c for c in clientes}
    for c in clientes:
        p = PAISES[c["pais"]]
        conv = (lambda d: 1.0) if p["moneda"] == "USD" else (lambda d, m=p["moneda"]: tc(m, d))
        for s in c["subs"]:
            fin = s["fin"] or CORTE + timedelta(days=1)
            if s["tipo"] in ("alta", "reactivacion") and s["ini"].day != 1:
                dm = dias_mes(s["ini"].year, s["ini"].month)
                prorrata = (dm - s["ini"].day + 1) / dm
                facturas.append([c, "suscripcion", primer_dia(s["ini"]), s["ini"], round(s["precio"] * prorrata * conv(s["ini"]), 2)])
            for m in meses(s["ini"], min(fin - timedelta(days=1), CORTE)):
                if s["ini"] <= m < fin:
                    facturas.append([c, "suscripcion", m, m, round(s["precio"] * conv(m), 2)])
    for (cid, mes), monto in tpv.items():
        emision = sumar_meses(mes, 1)
        if emision > CORTE:
            continue
        c = por_id[cid]
        s = suscripcion_en(c, ultimo_dia(mes)) or max((x for x in c["subs"] if x["ini"] <= ultimo_dia(mes)),
                                                      key=lambda x: x["ini"])
        facturas.append([c, "comision_transacciones", mes, emision, round(monto * PLANES[s["plan"]][1], 2)])

    facturas.sort(key=lambda f: (f[3], f[0]["id"], f[1]))
    consecutivo = defaultdict(int)
    filas_f, cobros = [], []
    for i, (c, concepto, periodo, emision, subtotal) in enumerate(facturas):
        fid = i + 1
        p = PAISES[c["pais"]]
        consecutivo[(c["pais"], emision.year)] += 1
        numero = f"{c['pais']}-{emision.year}-{consecutivo[(c['pais'], emision.year)]:06d}"
        impuesto = round(subtotal * p["iva"], 2)
        total = round(subtotal + impuesto, 2)
        venc = emision + timedelta(days=15)
        anulada = R.random() < .008
        pagado = 0.0
        if not anulada:
            cerca_baja = c["baja"] is not None and timedelta(0) <= c["baja"] - emision <= timedelta(days=45)
            u = R.random()
            if u < (.35 if cerca_baja else .04):
                pass
            elif u < .85:
                fc = emision + timedelta(days=R.randint(0, 3))
                if fc <= CORTE:
                    cobros.append((fid, fc, total, "debito_automatico"))
                    pagado = total
            else:
                metodo = elegir({"transferencia": .7, "tarjeta": .3})
                fc = emision + timedelta(days=R.randint(16, 75))
                if R.random() < .3:
                    p1 = round(total * .5, 2)
                    fc2 = fc + timedelta(days=R.randint(5, 30))
                    for f, m in ((fc, p1), (fc2, round(total - p1, 2))):
                        if f <= CORTE:
                            cobros.append((fid, f, m, metodo))
                            pagado += m
                elif fc <= CORTE:
                    cobros.append((fid, fc, total, metodo))
                    pagado = total
        if anulada:
            estado = "anulada"
        elif pagado >= total - .01:
            estado = "pagada"
        elif venc < CORTE:
            estado = "vencida"
        else:
            estado = "pendiente"
        filas_f.append((fid, numero, c["id"], concepto, periodo, emision, venc, p["moneda"], subtotal, impuesto,
                        total, estado))
    cobros.sort(key=lambda x: (x[1], x[0]))
    filas_cobros = [(i + 1, *x) for i, x in enumerate(cobros)]

    # Presupuesto (objetivos mensuales por país): optimista respecto a lo real
    real = defaultdict(float)
    for c in clientes:
        real[(primer_dia(c["registro"].date()), c["pais"], "nuevos_clientes")] += 1
        for s in c["subs"]:
            for m in meses(s["ini"], min((s["fin"] or CORTE + timedelta(days=1)) - timedelta(days=1), CORTE)):
                fm = ultimo_dia(m)
                if s["ini"] <= fm and (s["fin"] is None or fm < s["fin"]):
                    real[(m, c["pais"], "mrr_usd")] += s["precio"]
    pais_camp = {c["id"]: c["pais"] for c in campanas}
    for g in gasto:
        real[(primer_dia(g[0]), pais_camp[g[1]], "gasto_marketing_usd")] += g[5]
    presupuesto = []
    for pais, p in PAISES.items():
        ultimo = {}
        for m in meses(p["lanz"], date(2026, 12, 1)):
            for met in ("nuevos_clientes", "mrr_usd", "gasto_marketing_usd"):
                if m <= primer_dia(CORTE):
                    v = real.get((m, pais, met), 0) * R.uniform(.88, 1.18)
                    if v == 0:
                        v = ultimo.get(met, 0) * 1.03
                else:
                    v = ultimo.get(met, 0) * R.uniform(1.02, 1.05)
                ultimo[met] = v
                presupuesto.append((m, pais, met, f"{round(v):.0f}" if met == "nuevos_clientes" else f"{v:.2f}"))
    return filas_f, filas_cobros, presupuesto


# ---------------------------------------------------------------------------
# 7. Eventos web (para sesionización, funnels y atribución)
# ---------------------------------------------------------------------------
PAGINAS = {"/": 4, "/precios": 3, "/funcionalidades/cobros-qr": 2, "/funcionalidades/credito": 2,
           "/casos-de-exito": 1, "/blog/como-aceptar-pagos-con-tarjeta": 1.5, "/blog/flujo-de-caja-pyme": 1.5,
           "/blog/facturacion-electronica": 1, "/ayuda": .8}


def utm_de(canal, campana=None):
    if canal in PAGADOS:
        src = {1: "google", 2: "facebook", 3: "linkedin", 4: "tiktok"}[canal]
        return src, ("cpc" if canal == 1 else "paid_social"), campana["nombre"] if campana else None
    if canal == 5:
        return ("google", "organic", None) if R.random() < .6 else (None, None, None)
    if canal == 6:
        return "referido", "referral", None
    if canal == 7:
        return "newsletter", "email", f"newsletter_{R.randint(1, 40):02d}"
    return None, None, None


def generar_eventos_web(leads, clientes, primera_tx, campanas):
    eventos = []
    cliente_por_lead = {c["lead"]["id"]: c for c in clientes}
    camp_por_pais = defaultdict(list)
    for c in campanas:
        camp_por_pais[c["pais"]].append(c)

    def sesion(visitante, inicio, pais, disp, utm, n_pv, cierre=()):
        t = inicio
        for _ in range(n_pv):
            eventos.append([t, visitante, None, "page_view", elegir(PAGINAS), disp, pais, *utm])
            t += timedelta(seconds=R.randint(10, 240))
        for tipo, pagina in cierre:
            eventos.append([t, visitante, None, tipo, pagina, disp, pais, *utm])
            t += timedelta(seconds=R.randint(30, 300))
        return t

    def toque_previo(pais, f):
        u = R.random()
        if u < .35:
            return (None, None, None)
        if u < .65:
            return ("google", "organic", None)
        activas = [c for c in camp_por_pais[pais] if c["ini"] <= f <= c["fin"]]
        if activas:
            c = R.choice(activas)
            return utm_de(c["canal"], c)
        return ("google", "organic", None)

    for l in leads:
        if l["visitante"] is None:
            continue
        disp = elegir({"mobile": .58, "desktop": .38, "tablet": .04})
        n_ses = elegir({1: .45, 2: .30, 3: .15, 4: .10})
        previas = sorted(l["fecha"] - timedelta(days=R.uniform(.2, 21)) for _ in range(n_ses - 1))
        for ini in previas:
            sesion(l["visitante"], ini.replace(microsecond=0), l["pais"], disp,
                   toque_previo(l["pais"], ini.date()), R.randint(1, 5))
        n_pv = R.randint(1, 4)
        dur = n_pv * 125 + 165
        ini = l["fecha"] - timedelta(seconds=dur)
        t = sesion(l["visitante"], ini, l["pais"], disp, utm_de(l["canal"], l["campana"]), n_pv,
                   cierre=[("registro_iniciado", "/registro")])
        eventos.append([max(t, l["fecha"]), l["visitante"], None, "registro_completado", "/registro/confirmacion",
                        disp, l["pais"], *utm_de(l["canal"], l["campana"])])
        c = cliente_por_lead.get(l["id"])
        if c is not None:
            kyc = c["registro"] - timedelta(hours=R.uniform(1, 72))
            if kyc > l["fecha"]:
                eventos.append([kyc.replace(microsecond=0), l["visitante"], None, "kyc_enviado", "/app/verificacion",
                                disp, l["pais"], None, None, None])
            eventos.append([c["registro"], l["visitante"], c["id"], "cuenta_activada", "/app/inicio", disp,
                            l["pais"], None, None, None])
            if c["id"] in primera_tx:
                eventos.append([primera_tx[c["id"]], l["visitante"], c["id"], "primera_transaccion", "/app/cobros",
                                disp, l["pais"], None, None, None])

    n_anon = int(sum(1 for l in leads if l["visitante"]) * 1.3)
    paises = list(PAISES)
    for _ in range(n_anon):
        pais = elegir({k: PAISES[k]["peso"] for k in paises})
        f = d_rand(max(INICIO, PAISES[pais]["lanz"]), CORTE)
        vis = f"v_{R.getrandbits(48):012x}"
        disp = elegir({"mobile": .62, "desktop": .34, "tablet": .04})
        for s in range(elegir({1: .7, 2: .3})):
            ini = dt_local(f + timedelta(days=s * R.randint(1, 10)), PAISES[pais]["offset"])
            if ini.date() > CORTE:
                break
            cierre = [("registro_iniciado", "/registro")] if R.random() < .12 else ()
            sesion(vis, ini, pais, disp, toque_previo(pais, ini.date()), R.randint(1, 6), cierre)

    eventos.sort(key=lambda e: (e[0], e[1]))
    return [(i + 1, e[1], e[2], e[0], e[3], e[4], e[5], e[6], e[7], e[8], e[9]) for i, e in enumerate(eventos)]


# ---------------------------------------------------------------------------
# 8. Capa RAW (datos sucios, tal como llegan de los sistemas fuente)
# ---------------------------------------------------------------------------
VARIANTES_PAIS = {
    "MX": ["México", "Mexico", "MEXICO", "mx", "MX ", " méxico"],
    "GT": ["Guatemala", "GUATEMALA", "gt", "Guate", "Guatemala "],
    "CO": ["Colombia", "COLOMBIA", "co", "Col."],
    "SV": ["El Salvador", "EL SALVADOR", "Salvador", "sv"],
    "CR": ["Costa Rica", "COSTA RICA", "CR", "costa rica"],
    "PE": ["Perú", "Peru", "PERU", "pe"],
}


def ensuciar_texto(s):
    v = R.random()
    if v < .2:
        s = s.upper()
    elif v < .35:
        s = s.lower()
    if R.random() < .15:
        s = f"  {s} "
    if R.random() < .1:
        s = s.replace(" ", "  ", 1)
    return s


def generar_raw(leads, opps, txs, cuentas_por_id_cliente):
    opp_por_lead = {o["lead"]["id"]: o for o in opps}
    etapa_var = {"ganada": ["Ganada", "GANADA", "won", "Cerrada ganada"],
                 "perdida": ["Perdida", "lost", "Cerrada perdida", "PERDIDA"]}
    filas = []
    muestra = [l for l in leads if l["canal"] in (3, 8, 9) or R.random() < .12]
    for l in muestra:
        o = opp_por_lead.get(l["id"])
        copias = 1 + (R.random() < .10) + (R.random() < .02)
        for _ in range(copias):
            f = l["fecha"]
            fmt = elegir({"%Y-%m-%d": .4, "%d/%m/%Y": .3, "%m-%d-%Y %H:%M": .15, "%Y%m%d": .1, "": .05})
            email = l["email"]
            v = R.random()
            if v < .15:
                email = email.upper()
            elif v < .25:
                email = f" {email} "
            elif v < .28:
                email = "N/A"
            elif v < .31:
                email = None
            tel = f"{PAISES[l['pais']]['lada']}{R.randint(20000000, 99999999)}"
            tel = elegir({tel: .3, tel.replace("+", "00"): .15, f"({tel[:4]}) {tel[4:8]}-{tel[8:]}": .25,
                          tel[len(PAISES[l['pais']]['lada']):]: .25, "": .05})
            monto = None if o is None else o["monto"] * 12
            if monto is not None:
                monto = elegir({f"${monto:,.2f}": .3, f"{monto:.1f}": .3, f"USD {monto:.0f}": .2,
                                f"{monto:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."): .1, "N/A": .1})
            if o is None:
                etapa = R.choice(["Nuevo", "nuevo", "Lead", "Sin contactar"])
            else:
                etapa = R.choice(etapa_var.get(o["etapa"], [o["etapa"], o["etapa"].capitalize(), o["etapa"].upper()]))
            filas.append((R.choice([f"C-{l['id']:06d}", str(l["id"]), f"c{l['id']}"]),
                          ensuciar_texto(l["contacto"]), email, tel, ensuciar_texto(l["comercial"]),
                          R.choice(VARIANTES_PAIS[l["pais"]]), f.strftime(fmt) if fmt else None, monto, etapa))
    R.shuffle(filas)

    # Webhooks del procesador de pagos: entregas duplicadas y fuera de orden (últimos 30 días)
    eventos = []
    desde = datetime(CORTE.year, CORTE.month, CORTE.day, tzinfo=timezone.utc) - timedelta(days=30)
    limite = datetime(CORTE.year, CORTE.month, CORTE.day, 23, 59, 59, tzinfo=timezone(timedelta(hours=-6)))

    def emitir(tipo, ocurrido, t, estado):
        datos = {"transaccion_id": t[11], "cuenta_id": t[1], "monto": f"{t[4]:.2f}", "moneda": t[5], "estado": estado}
        if t[7] and estado == "rechazada":
            datos["codigo_rechazo"] = t[7]
        ev_id = f"evt_{R.getrandbits(64):016x}"
        payload = json.dumps({"id": ev_id, "tipo": tipo, "ocurrido_en": ocurrido.astimezone(timezone.utc).isoformat(),
                              "datos": datos}, ensure_ascii=False)
        recibido = ocurrido + timedelta(seconds=R.uniform(.1, 5))
        if R.random() < .03:
            recibido += timedelta(minutes=R.randint(5, 240))
        for k in range(1 + (R.random() < .07)):
            r = recibido + timedelta(seconds=k * R.uniform(1, 600))
            if r <= limite:
                eventos.append([r.replace(microsecond=(r.microsecond // 1000) * 1000), ev_id, tipo, payload])

    for t in txs:
        if t[0] < desde:
            continue
        emitir("transaccion.creada", t[0], t, "pendiente")
        t2 = t[0] + timedelta(seconds=R.uniform(.5, 90))
        final = "aprobada" if t[6] == "revertida" else t[6]
        emitir("transaccion.actualizada", t2, t, final)
        if t[6] == "revertida":
            emitir("transaccion.revertida", t2 + timedelta(days=R.uniform(.5, 4)), t, "revertida")
    eventos.sort(key=lambda e: (e[0], e[1]))
    filas_ev = [(i + 1, e[1], e[2], e[0].astimezone(timezone.utc), e[3]) for i, e in enumerate(eventos)]
    return filas, filas_ev


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    print("Generando datos de PagaYa (semilla", SEMILLA, ") ...")

    filas_tc, serie_tc = generar_tipos_cambio()

    def tc(moneda, d):
        if moneda == "USD":
            return 1.0
        return serie_tc[moneda][min(d, CORTE)]

    emps, salarios, ausencias, evaluaciones = generar_rrhh()
    campanas, gasto, leads = generar_marketing()
    clientes, opps, subs = generar_comercial(leads, emps)
    filas_cuentas, filas_tx, txs, tpv, primera_tx = generar_fintech(clientes, tc)
    prestamos, cuotas, pagos = generar_prestamos(clientes, emps, tc)
    facturas, cobros, presupuesto = generar_finanzas(clientes, tpv, tc, campanas, gasto)
    eventos_web = generar_eventos_web(leads, clientes, primera_tx, campanas)
    crm_raw, pagos_api_raw = generar_raw(leads, opps, txs, None)

    # Cuotas de venta (objetivo de nuevo MRR mensual por ejecutivo)
    cuotas_venta = []
    for e in emps:
        if e["puesto"] != "Ejecutivo de Ventas":
            continue
        fin = e["salida"] or date(2026, 12, 31)
        for m in meses(max(e["ingreso"], INICIO), fin):
            trimestres_desde = ((m.year - 2024) * 12 + m.month - 1) // 3
            base = {"Junior": 80, "Mid": 110, "Senior": 140}[e["nivel"]] * (1 + .04 * trimestres_desde)
            cuotas_venta.append((e["id"], m, float(round(base / 10) * 10)))

    # --- Escritura ---------------------------------------------------------
    escribir("comun.paises", ["codigo_pais", "nombre", "moneda", "zona_horaria", "fecha_lanzamiento", "tasa_impuesto"],
             [(k, p["nombre"], p["moneda"], p["tz"], p["lanz"], f"{p['iva']:.4f}") for k, p in PAISES.items()])
    escribir("comun.tipos_cambio", ["fecha", "moneda", "unidades_por_usd"], filas_tc)

    escribir("rrhh.departamentos", ["departamento_id", "nombre", "centro_costo"], [(d[0], d[1], d[2]) for d in DEPTOS])
    escribir("rrhh.empleados",
             ["empleado_id", "nombre", "apellido", "email", "genero", "fecha_nacimiento", "fecha_ingreso",
              "fecha_salida", "motivo_salida", "departamento_id", "puesto", "nivel", "jefe_id", "codigo_pais",
              "modalidad"],
             [(e["id"], e["nombre"], e["apellido"], e["email"], e["genero"], e["nacimiento"], e["ingreso"],
               e["salida"], e["motivo"], e["depto"], e["puesto"], e["nivel"], e["jefe_id"], e["pais"],
               e["modalidad"]) for e in emps])
    escribir("rrhh.historial_salarios",
             ["empleado_id", "fecha_inicio", "fecha_fin", "salario_mensual_usd", "nivel", "motivo"], salarios)
    escribir("rrhh.ausencias", ["ausencia_id", "empleado_id", "tipo", "fecha_inicio", "fecha_fin", "estado"], ausencias)
    escribir("rrhh.evaluaciones",
             ["evaluacion_id", "empleado_id", "periodo", "calificacion", "evaluador_id", "fecha_evaluacion"], evaluaciones)

    escribir("marketing.canales", ["canal_id", "codigo", "nombre", "tipo"], CANALES)
    escribir("marketing.campanas",
             ["campana_id", "nombre", "canal_id", "codigo_pais", "objetivo", "fecha_inicio", "fecha_fin",
              "presupuesto_usd", "estado"],
             [(c["id"], c["nombre"], c["canal"], c["pais"], c["objetivo"], c["ini"], c["fin"], c["presupuesto"],
               c["estado"]) for c in campanas])
    escribir("marketing.gasto_diario",
             ["fecha", "campana_id", "impresiones", "clics", "conversiones_plataforma", "gasto_usd"], gasto)
    escribir("marketing.leads",
             ["lead_id", "fecha_creacion", "visitante_id", "nombre_contacto", "email", "empresa", "tamano_empresa",
              "codigo_pais", "canal_id", "campana_id"],
             [(l["id"], l["fecha"], l["visitante"], l["contacto"], l["email"], l["comercial"], l["tamano"], l["pais"],
               l["canal"], l["campana"]["id"] if l["campana"] else None) for l in leads])

    escribir("comercial.planes", ["plan_id", "nombre", "precio_lista_usd", "comision_pct"],
             [(k, v[0], precio_lista(k, CORTE), f"{v[1]:.4f}") for k, v in PLANES.items()])
    escribir("comercial.clientes",
             ["cliente_id", "lead_id", "razon_social", "nombre_comercial", "industria", "tamano_empresa",
              "codigo_pais", "ciudad", "email_contacto", "telefono", "fecha_registro", "ejecutivo_id", "estado",
              "fecha_baja"],
             [(c["id"], c["lead"]["id"], c["razon"], c["comercial"], c["industria_publica"], c["tamano"], c["pais"],
               c["ciudad"], c["email"], c["telefono"], c["registro"], c["ejecutivo"], c["estado"], c["baja"])
              for c in clientes])
    escribir("comercial.suscripciones",
             ["suscripcion_id", "cliente_id", "plan_id", "fecha_inicio", "fecha_fin", "precio_mensual_usd",
              "tipo_movimiento", "motivo_baja"], subs)
    escribir("comercial.oportunidades",
             ["oportunidad_id", "lead_id", "cliente_id", "ejecutivo_id", "plan_id", "monto_mensual_estimado_usd",
              "etapa_actual", "fecha_creacion", "fecha_cierre", "motivo_perdida"],
             [(o["id"], o["lead"]["id"], o["cliente"], o["ej"]["id"], o["plan"], o["monto"], o["etapa"],
               o["creacion"], o["cierre"], o["motivo"]) for o in opps])
    escribir("comercial.oportunidades_historial", ["oportunidad_id", "etapa", "fecha_cambio"],
             [(o["id"], e, f) for o in opps for e, f in o["hist"]])
    escribir("comercial.cuotas_ventas", ["ejecutivo_id", "mes", "cuota_nuevo_mrr_usd"], cuotas_venta)

    escribir("fintech.cuentas",
             ["cuenta_id", "cliente_id", "numero_cuenta", "moneda", "fecha_apertura", "fecha_cierre", "estado"],
             filas_cuentas)
    escribir("fintech.transacciones",
             ["transaccion_id", "cuenta_id", "fecha_hora", "tipo", "metodo", "monto", "moneda", "estado",
              "codigo_rechazo", "es_fraude", "metadata"], filas_tx)
    escribir("fintech.prestamos",
             ["prestamo_id", "cliente_id", "analista_id", "fecha_desembolso", "monto_principal", "moneda",
              "tasa_interes_anual", "plazo_meses", "proposito", "estado"], prestamos)
    escribir("fintech.cuotas_prestamo",
             ["prestamo_id", "numero_cuota", "fecha_vencimiento", "monto_capital", "monto_interes", "monto_cuota"],
             cuotas)
    escribir("fintech.pagos_prestamo",
             ["pago_id", "prestamo_id", "numero_cuota", "fecha_pago", "monto_pagado", "canal_pago"], pagos)

    escribir("finanzas.facturas",
             ["factura_id", "numero_factura", "cliente_id", "concepto", "periodo", "fecha_emision",
              "fecha_vencimiento", "moneda", "subtotal", "impuesto", "total", "estado"], facturas)
    escribir("finanzas.cobros", ["cobro_id", "factura_id", "fecha_cobro", "monto", "metodo"], cobros)
    escribir("finanzas.presupuesto", ["mes", "codigo_pais", "metrica", "valor_objetivo"], presupuesto)

    escribir("marketing.eventos_web",
             ["evento_id", "visitante_id", "cliente_id", "fecha_hora", "tipo_evento", "pagina", "dispositivo",
              "codigo_pais", "utm_source", "utm_medium", "utm_campaign"], eventos_web)

    escribir("raw.crm_contactos_export",
             ["id_contacto", "nombre_completo", "email", "telefono", "empresa", "pais", "fecha_alta",
              "monto_potencial", "etapa"], crm_raw)
    escribir("raw.eventos_pagos_api", ["id_ingesta", "event_id", "tipo_evento", "recibido_en", "payload"], pagos_api_raw)

    ancho = max(len(t) for t, _ in TABLAS)
    for t, n in TABLAS:
        print(f"  {t:<{ancho}}  {n:>9,} filas")
    print(f"Listo. CSVs en {SALIDA}")


if __name__ == "__main__":
    main()
