"""
extraer_presidencial_municipios.py
================================================================================
Extrae los resultados de primera vuelta presidencial 2026 a nivel municipal
desde la API de la Registraduría, estandariza con el Maestro de Municipios
de Esri Colombia y exporta un CSV/XLSX con un registro por municipio
(el candidato ganador) más las métricas electorales del territorio.

CAMPOS DE SALIDA
────────────────────────────────────────────────────────────────────────────────
  dpto_ccdgo             Código departamento Esri (2 dígitos)
  mpio_ccdgo             Código municipio Esri (3 dígitos)
  mpio_cdpmp             Código municipio completo (5 dígitos)
  departamento           Nombre departamento (nomenclatura Esri)
  municipio              Nombre municipio (nomenclatura Esri)
  amb                    Código territorio API (5 dígitos)
  censo_electoral        Censo electoral total
  votantes               Votantes que participaron (absoluto)
  porcentaje_votantes    Votantes (%)
  abstencion             Abstención (absoluto)
  porcentaje_abstencion  Abstención (%)
  votos_validos          Votos válidos (absoluto)
  porcentaje_validos     Votos válidos (%)
  votos_blancos          Votos en blanco (absoluto)
  porcentaje_blancos     Votos en blanco (%)
  votos_nulos            Votos nulos (absoluto)
  porcentaje_nulos       Votos nulos (%)
  votos_no_marcados      Votos no marcados (absoluto)
  porcentaje_no_marcados Votos no marcados (%)
  codpar                 Código de partido
  codcan                 Código de candidato
  cedula                 Cédula del candidato
  candidato              Nombre completo candidato (presidente)
  vicepresidente         Nombre completo fórmula vicepresidencial
  votos                  Votos obtenidos (absoluto)
  porcentaje_votos       Votos obtenidos (%)

DEPENDENCIAS
────────────────────────────────────────────────────────────────────────────────
    pip install requests pandas openpyxl tqdm

USO
────────────────────────────────────────────────────────────────────────────────
    Coloca este script junto a Maestro_Municipios_Colombia.csv y ejecuta:
        python extraer_presidencial_municipios.py

    El nomenclator.json se descarga automáticamente si no está presente.
================================================================================
"""

import requests
import json
import time
import sys
import csv
from pathlib import Path
from datetime import datetime

import pandas as pd
from tqdm import tqdm

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURACIÓN
# ─────────────────────────────────────────────────────────────────────────────

BASE_ACT     = "https://resultados.registraduria.gov.co/json/ACT/PR"
BASE_WEB     = "https://resultados.registraduria.gov.co/json/web"
BASE_DIR     = Path(__file__).parent
MAESTRO_CSV  = BASE_DIR / "Maestro_Municipios_Colombia.csv"
NOMENCLATOR  = BASE_DIR / "nomenclator_presidencial.json"
OUTPUT_CSV   = BASE_DIR / "presidencial_municipios.csv"
OUTPUT_XLSX  = BASE_DIR / "presidencial_municipios.xlsx"

PAUSA        = 0.35    # segundos entre requests
SSL_VERIFY   = False   # certificado autofirmado en la Registraduría

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept" : "application/json, text/plain, */*",
    "Referer": "https://resultados.registraduria.gov.co/",
    "Origin" : "https://resultados.registraduria.gov.co",
}

# Suprimir advertencia SSL (certificado autofirmado de la Registraduría)
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# ─────────────────────────────────────────────────────────────────────────────
# UTILIDADES HTTP
# ─────────────────────────────────────────────────────────────────────────────

def get_json(url: str) -> dict | list | None:
    try:
        r = requests.get(url, headers=HEADERS, timeout=15, verify=SSL_VERIFY)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception:
        return None


# ─────────────────────────────────────────────────────────────────────────────
# PASO 1 — NOMENCLATOR: obtener todos los municipios con su código co
# ─────────────────────────────────────────────────────────────────────────────

def _norm(texto: str) -> str:
    """Mayúsculas sin tildes para comparación de nombres."""
    texto = str(texto).strip().upper()
    return ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )


def cargar_nomenclator() -> dict:
    """
    Lee el nomenclator (estructura plana amb[]) y devuelve:
        {co_api_municipio: {co, nombre, co_depto_api, nombre_depto}, ...}

    NOTA: el nomenclator usa códigos propios (co_api) distintos a DIVIPOLA.
    La traducción a códigos Esri/DIVIPOLA se hace en cargar_maestro().
    Solo incluye municipios colombianos (l=3) excluyendo consulados (co_depto 88).
    """
    if NOMENCLATOR.exists():
        print("  Leyendo nomenclator local...")
        with open(NOMENCLATOR, encoding="utf-8") as f:
            data = json.load(f)
    else:
        print("  Descargando nomenclator desde la API...")
        data = None
        for url in [
            f"{BASE_WEB}/nomenclator.json",
            f"{BASE_ACT.replace('/PR', '')}/nomenclator.json",
        ]:
            data = get_json(url)
            if data:
                with open(NOMENCLATOR, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                print(f"  Nomenclator guardado: {NOMENCLATOR.name}")
                break
        if data is None:
            sys.exit("  ✗ No se pudo obtener el nomenclator. Descárgalo manualmente.")

    # El nomenclator tiene estructura: {amb: [{ambitos: [...]}]}
    # Cada ámbito tiene: i (índice), n (nombre), co (código api), l (nivel),
    #                    p (padres como lista de {l, p:[índices]}),
    #                    h (hijos como lista de {l, p:[índices]})
    ambitos = data["amb"][0]["ambitos"]

    # Índice por i para resolver relaciones padre-hijo
    idx = {a["i"]: a for a in ambitos}

    # Extraer departamentos (l=2) para lookup por índice
    deptos = {a["i"]: a for a in ambitos if a.get("l") == 2}

    municipios = {}
    for a in ambitos:
        if a.get("l") != 3:
            continue
        co_mpio = str(a["co"]).strip()
        co_depto_api = co_mpio[:2]

        # Excluir consulados (co_depto 88)
        if co_depto_api == "88":
            continue

        # Encontrar depto padre por la lista p (padres de nivel 2)
        nombre_depto = ""
        for rel in a.get("p", []):
            if rel.get("l") == 2:
                padre_i = rel["p"][0]
                nombre_depto = deptos.get(padre_i, {}).get("n", "")
                break

        municipios[co_mpio] = {
            "co"          : co_mpio,
            "nombre"      : a["n"],
            "co_depto"    : co_depto_api,
            "nombre_depto": nombre_depto,
        }

    print(f"  Municipios en nomenclator: {len(municipios)}")
    return municipios


# ─────────────────────────────────────────────────────────────────────────────
# PASO 2 — MAESTRO: construir lookup co_api → códigos y nombres Esri
# ─────────────────────────────────────────────────────────────────────────────

def cargar_maestro() -> dict:
    """
    Lee el Maestro_Municipios_Colombia.csv y construye dos estructuras:
      1. lookup_divipola: {mpio_cdpmp_divipola: {...}} para estandarizar
      2. mapeo_api:       {co_api_municipio: mpio_cdpmp_divipola} para cruzar

    El cruce se hace por nombre: co_api[:2] → dpto_divipola (por nombre depto),
    luego nombre municipio → mpio_cdpmp dentro de ese departamento.
    """
    if not MAESTRO_CSV.exists():
        sys.exit(f"  ✗ No se encontró {MAESTRO_CSV.name}. Colócalo junto al script.")

    df = pd.read_csv(MAESTRO_CSV, dtype=str, encoding="utf-8-sig").fillna("")

    # Lookup DIVIPOLA completo
    lookup_divipola = {}
    # Lookup por depto+nombre para el cruce con co_api
    por_depto_nombre = {}

    for _, row in df.iterrows():
        cdpmp = str(row["mpio_cdpmp"]).strip().zfill(5)
        dpto  = str(row["dpto_ccdgo"]).strip().zfill(2)
        if not cdpmp or cdpmp == "00000" or not dpto or dpto == "00":
            continue

        esri = {
            "dpto_ccdgo" : dpto,
            "mpio_ccdgo" : str(row["mpio_ccdgo"]).strip().zfill(3),
            "mpio_cdpmp" : cdpmp,
            "departamento": row["departamento_esri"].strip(),
            "municipio"  : row["municipio_esri"].strip(),
        }
        lookup_divipola[cdpmp] = esri

        # Clave por (dpto_divipola, nombre_registraduria_normalizado)
        key = dpto + "|" + _norm(row["municipio_registraduria"])
        por_depto_nombre[key] = cdpmp

    print(f"  Registros en maestro: {len(lookup_divipola)}")
    return lookup_divipola, por_depto_nombre


# Correcciones explícitas: co_depto_api (API) -> dpto_ccdgo (DIVIPOLA/Esri)
# Necesarias para los 4 departamentos con nombres abreviados o distintos en la API
DEPTO_API_TO_DIVIPOLA = {
    "60": "91",  # Amazonas
    "01": "05",  # Antioquia
    "40": "81",  # Arauca
    "03": "08",  # Atlántico
    "16": "11",  # Bogotá D.C.   ← API dice "BOGOTA D.C." sin coma
    "05": "13",  # Bolívar
    "07": "15",  # Boyacá
    "09": "17",  # Caldas
    "44": "18",  # Caquetá
    "11": "19",  # Cauca
    "12": "20",  # Cesar
    "17": "27",  # Chocó
    "13": "23",  # Córdoba
    "15": "25",  # Cundinamarca
    "50": "94",  # Guainía
    "54": "95",  # Guaviare
    "19": "41",  # Huila
    "48": "44",  # La Guajira
    "21": "47",  # Magdalena
    "52": "50",  # Meta
    "23": "52",  # Nariño
    "25": "54",  # Norte de Santander  ← API dice "NORTE DE SAN" (truncado)
    "64": "86",  # Putumayo
    "26": "63",  # Quindío
    "24": "66",  # Risaralda
    "56": "88",  # San Andrés          ← API dice "SAN ANDRES" (abreviado)
    "27": "68",  # Santander
    "28": "70",  # Sucre
    "29": "73",  # Tolima
    "31": "76",  # Valle del Cauca     ← API dice "VALLE" (abreviado)
    "68": "97",  # Vaupés
    "72": "99",  # Vichada
    "46": "85",  # Casanare
}


def construir_mapeo_api(municipios_nom: dict, por_depto_nombre: dict,
                        lookup_divipola: dict) -> dict:
    """
    Construye {co_api_municipio: mpio_cdpmp_divipola} cruzando por nombre.

    Estrategia:
      - co_api[:2] = co_depto_api → traducir a dpto_ccdgo DIVIPOLA
        usando DEPTO_API_TO_DIVIPOLA (tabla explícita, 100% confiable)
      - Luego buscar municipio por nombre dentro de ese departamento
        en el maestro (columna municipio_registraduria normalizada)
    """
    # Correcciones manuales de municipios con nombre distinto entre API y maestro
    # co_api_municipio -> mpio_cdpmp_divipola
    MPIO_MANUAL = {
        "68010": "97777",   # MORICHAL (PAPUNAGUA) en API → Papunahua en maestro (Vaupés)
    }

    mapeo     = {}
    sin_depto = []
    sin_mpio  = []

    for co_api, info in municipios_nom.items():
        # Corrección manual primero
        if co_api in MPIO_MANUAL:
            mapeo[co_api] = MPIO_MANUAL[co_api]
            continue

        co_d     = info["co_depto"]
        dpto_div = DEPTO_API_TO_DIVIPOLA.get(co_d)

        if not dpto_div:
            sin_depto.append((co_api, info["nombre_depto"]))
            continue

        nombre_n = _norm(info["nombre"])
        key      = dpto_div + "|" + nombre_n
        cdpmp    = por_depto_nombre.get(key)

        if cdpmp:
            mapeo[co_api] = cdpmp
        else:
            sin_mpio.append((co_api, info["nombre"], dpto_div))

    if sin_depto:
        print(f"  ⚠ {len(sin_depto)} municipios con co_depto_api no reconocido:")
        for co, n in sin_depto[:5]:
            print(f"    co_api={co}  depto={n}")
    if sin_mpio:
        print(f"  ⚠ {len(sin_mpio)} municipios sin match por nombre en maestro:")
        for co, n, d in sin_mpio[:10]:
            print(f"    co_api={co}  nombre={n}  dpto_div={d}")

    print(f"  Municipios mapeados a DIVIPOLA: {len(mapeo)} / {len(municipios_nom)}")
    return mapeo


# ─────────────────────────────────────────────────────────────────────────────
# PASO 3 — EXTRACCIÓN: descargar y parsear JSON por municipio
# ─────────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────
# DICCIONARIO DE CANDIDATOS
# Clave: nombre en mayúsculas sin tildes tal como viene de la API
#        (NOMCAN + " " + APECAN  o  NOMCAN2 + " " + APECAN2)
# Valor: (nombre estandarizado presidente/vice, nombre estandarizado vice/pres)
# Fuente: lista oficial Registraduría Nacional — primera vuelta 31 mayo 2026
# ─────────────────────────────────────────────────────────────────────────────
CANDIDATOS = {
    # Presidente                               → nombre correcto
    "IVAN CEPEDA CASTRO"                     : "Iván Cepeda Castro",
    "ABELARDO DE LA ESPRIELLA"               : "Abelardo De La Espriella Osorio",
    "PALOMA VALENCIA LASERNA"                : "Paloma Valencia Laserna",
    "SERGIO FAJARDO VALDERRAMA"              : "Sergio Fajardo Valderrama",
    "CLAUDIA LOPEZ HERNANDEZ"                : "Claudia López Hernández",
    "ROY BARRERAS MONTEALEGRE"               : "Roy Leonardo Barreras Montealegre",
    "JUAN MANUEL GALAN PACHON"               : "Juan Manuel Galán Pachón",
    "CLARA LOPEZ OBREGON"                    : "Clara Eugenia López Obregón",
    "JUAN CARLOS PINZON BUENO"               : "Juan Carlos Pinzón Bueno",
    "DANIEL QUINTERO CALLE"                  : "Daniel Quintero Calle",
    "SANTIAGO BOTERO"                        : "Santiago Botero Giraldo",
    "CARLOS CUEVAS"                          : "Carlos Cuevas Barrero",
    "MAURICIO LIZCANO"                       : "Mauricio Lizcano Arango",
    "HECTOR PINEDA SALAZAR"                  : "Héctor Elías Pineda Salazar",
    # Vicepresidentes
    "AIDA MARINA QUILCUE VIVAS"              : "Aida Marina Quilcué Vivas",
    "JOSE MANUEL RESTREPO ABONDANO"          : "José Manuel Restrepo Abondano",
    "JUAN DANIEL OVIEDO ARANGO"              : "Juan Daniel Oviedo Arango",
    "EDNA CRISTINA BONILLA SEBÁ"             : "Edna Cristina Bonilla Sebá",
    "EDNA BONILLA SEBA"                      : "Edna Cristina Bonilla Sebá",
    "LEONARDO HUERTA GUTIERREZ"              : "Leonardo Humberto Huerta Gutiérrez",
    "LEONARDO HUMBERTO HUERTA GUTIERREZ"     : "Leonardo Humberto Huerta Gutiérrez",
    "VICTORIA DAVILA HOYOS"                  : "Victoria Eugenia Dávila Hoyos",
    "VICTORIA EUGENIA DAVILA HOYOS"          : "Victoria Eugenia Dávila Hoyos",
    "DAVID LUNA SANCHEZ"                     : "David Andrés Luna Sánchez",
    "DAVID ANDRES LUNA SANCHEZ"              : "David Andrés Luna Sánchez",
    "MAURICIO CARDENAS SANTAMARIA"           : "Mauricio Cárdenas Santamaría",
    "ANIBAL GAVIRIA CORREA"                  : "Aníbal Gaviria Correa",
    "MARTHA BERNAL AMAYA"                    : "Martha Viviana Bernal Amaya",
    "MARTHA VIVIANA BERNAL AMAYA"            : "Martha Viviana Bernal Amaya",
}

import unicodedata

def quitar_tildes(texto: str) -> str:
    """Elimina tildes y convierte a mayúsculas para normalizar claves."""
    return ''.join(
        c for c in unicodedata.normalize('NFD', texto.upper())
        if unicodedata.category(c) != 'Mn'
    )

def nombre_completo(nom: str, ape: str) -> str:
    """
    Combina nombre y apellido, busca en el diccionario CANDIDATOS,
    y si no lo encuentra aplica capitalización estándar.
    """
    partes = f"{nom} {ape}".strip()
    if not partes:
        return ""
    clave = quitar_tildes(partes)
    if clave in CANDIDATOS:
        return CANDIDATOS[clave]
    # Fallback: title case preservando partículas comunes en minúscula
    PARTICULAS = {"de", "del", "la", "las", "los", "y", "e", "el"}
    tokens = partes.lower().split()
    resultado = []
    for i, t in enumerate(tokens):
        resultado.append(t if (i > 0 and t in PARTICULAS) else t.capitalize())
    return " ".join(resultado)


def parsear_resultado(co: str, data: dict) -> list[dict]:
    """
    Extrae TODOS los candidatos del JSON territorial.
    - Una fila por candidato (con votos, porcentaje, etc.)
    - Tres filas adicionales: Votos Nulos, Votos Blancos, Votos No Marcados
    - Todas las filas incluyen la columna candidato_ganador
    - Las métricas generales (votantes, abstención, etc.) se repiten en cada fila
    - Votos blancos/nulos/no marcados se eliminan de las métricas fijas
    """
    totales = data.get("totales", {}).get("act", {})
    if not totales:
        return []

    def val(campo):
        return totales.get(campo, "")

    # ── Métricas generales — SIN blancos/nulos/no marcados (van como filas) ──
    metricas = {
        "amb"                  : co,
        "censo_electoral"      : val("centota"),
        "votantes"             : val("votant"),
        "porcentaje_votantes"  : val("pvotant"),
        "abstencion"           : val("absten"),
        "porcentaje_abstencion": val("pabsten"),
        "votos_validos"        : val("votval"),
        "porcentaje_validos"   : val("pvotval"),
    }

    # ── Identificar ganador (mayor votos entre candidatos) ────────────────
    camaras   = data.get("camaras", [])
    mejor_vot = -1
    ganador   = ""

    for camara in camaras:
        for partido in camara.get("partotabla", []):
            act = partido.get("act", {})
            for can in act.get("cantotabla", []):
                try:
                    vot = int(str(can.get("vot", 0)).replace(",", ""))
                except ValueError:
                    vot = 0
                if vot > mejor_vot:
                    mejor_vot = vot
                    ganador   = nombre_completo(
                                    can.get("nomcan", ""),
                                    can.get("apecan", "")
                                )

    # ── Filas de candidatos ───────────────────────────────────────────────
    filas = []

    for camara in camaras:
        for partido in camara.get("partotabla", []):
            act = partido.get("act", {})
            for can in act.get("cantotabla", []):
                filas.append({
                    **metricas,
                    "codpar"            : act.get("codpar", ""),
                    "codcan"            : can.get("codcan", ""),
                    "cedula"            : can.get("cedula", ""),
                    "candidato"         : nombre_completo(
                                             can.get("nomcan", ""),
                                             can.get("apecan", "")
                                         ),
                    "vicepresidente"    : nombre_completo(
                                             can.get("nomcan2", ""),
                                             can.get("apecan2", "")
                                         ),
                    "votos"             : can.get("vot", ""),
                    "porcentaje_votos"  : can.get("pvot", ""),
                    "candidato_ganador" : ganador,
                })

    if not filas:
        return []

    # ── Filas especiales: Blancos, Nulos, No Marcados ─────────────────────
    fila_base = {**metricas, "codpar": "", "codcan": "", "cedula": "",
                 "vicepresidente": "", "candidato_ganador": ganador}

    filas.append({**fila_base,
                  "candidato"      : "Votos en Blanco",
                  "votos"          : val("votblan"),
                  "porcentaje_votos": val("pvotblan")})

    filas.append({**fila_base,
                  "candidato"      : "Votos Nulos",
                  "votos"          : val("votnul"),
                  "porcentaje_votos": val("pvotnul")})

    filas.append({**fila_base,
                  "candidato"      : "Votos No Marcados",
                  "votos"          : val("votnma"),
                  "porcentaje_votos": val("pvotnma")})

    return filas


# ─────────────────────────────────────────────────────────────────────────────
# PASO 4 — ESTANDARIZACIÓN: cruzar con maestro Esri
# ─────────────────────────────────────────────────────────────────────────────

def estandarizar(registro: dict, mapeo_api: dict, lookup_divipola: dict) -> dict:
    """
    Traduce co_api → mpio_cdpmp_divipola → nombres/códigos Esri.
    """
    co_api = str(registro.get("amb", "")).strip()
    cdpmp  = mapeo_api.get(co_api, "")
    esri   = lookup_divipola.get(cdpmp, {})

    return {
        "dpto_ccdgo"  : esri.get("dpto_ccdgo", ""),
        "mpio_ccdgo"  : esri.get("mpio_ccdgo", ""),
        "mpio_cdpmp"  : esri.get("mpio_cdpmp", cdpmp),
        "departamento": esri.get("departamento", ""),
        "municipio"   : esri.get("municipio", ""),
        **{k: v for k, v in registro.items()},
    }


# ─────────────────────────────────────────────────────────────────────────────
# PASO 5 — EXPORTAR
# ─────────────────────────────────────────────────────────────────────────────

COLUMNAS = [
    "dpto_ccdgo", "mpio_ccdgo", "mpio_cdpmp",
    "departamento", "municipio", "amb",
    "censo_electoral",
    "votantes", "porcentaje_votantes",
    "abstencion", "porcentaje_abstencion",
    "votos_validos", "porcentaje_validos",
    "codpar", "codcan", "cedula",
    "candidato", "vicepresidente",
    "votos", "porcentaje_votos",
    "candidato_ganador",
]


def exportar(filas: list[dict]):
    df = pd.DataFrame(filas, columns=COLUMNAS)

    # Ordenar por departamento y municipio
    df = df.sort_values(["dpto_ccdgo", "mpio_ccdgo"], na_position="last")

    # CSV
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"  ✅ CSV  → {OUTPUT_CSV.name}  ({len(df)} filas)")

    # XLSX — códigos como texto para conservar ceros a la izquierda
    with pd.ExcelWriter(OUTPUT_XLSX, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="municipios")
        ws = writer.sheets["municipios"]
        for col_letter in ["A", "B", "C", "F"]:   # dpto, mpio_ccdgo, mpio_cdpmp, amb
            for cell in ws[col_letter][1:]:
                cell.number_format = "@"
    print(f"  ✅ XLSX → {OUTPUT_XLSX.name}")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    inicio = datetime.now()
    print("=" * 65)
    print("EXTRACCIÓN PRESIDENCIAL 2026 — NIVEL MUNICIPAL")
    print("=" * 65)

    # ── 1. Cargar nomenclator y maestro ──────────────────────────────────
    print("\n[1/4] Cargando nomenclator...")
    municipios_nom = cargar_nomenclator()

    print("\n[2/4] Cargando maestro de municipios Esri...")
    lookup_divipola, por_depto_nombre = cargar_maestro()

    print("  Construyendo mapeo co_api → DIVIPOLA...")
    mapeo_api = construir_mapeo_api(municipios_nom, por_depto_nombre, lookup_divipola)

    # ── 2. Descarga con barra de progreso ────────────────────────────────
    print(f"\n[3/4] Descargando resultados de {len(municipios_nom)} municipios...")
    print(f"      (pausa {PAUSA}s entre requests — aprox. "
          f"{len(municipios_nom) * PAUSA / 60:.1f} min total)\n")

    resultados    = []
    sin_datos     = []
    sin_ganador   = []

    codigos = sorted(municipios_nom.keys())

    with tqdm(
        total=len(codigos),
        desc="  Descargando",
        unit="mpio",
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]",
        ncols=70,
    ) as barra:
        for co in codigos:
            url  = f"{BASE_ACT}/{co}.json"
            data = get_json(url)
            time.sleep(PAUSA)

            if data is None:
                sin_datos.append(co)
                barra.set_postfix_str(f"sin datos: {len(sin_datos)}", refresh=False)
            else:
                filas = parsear_resultado(co, data)
                if not filas:
                    sin_ganador.append(co)
                else:
                    for fila in filas:
                        resultados.append(estandarizar(fila, mapeo_api, lookup_divipola))

            barra.update(1)

    # ── 3. Exportar ───────────────────────────────────────────────────────
    print(f"\n[4/4] Exportando resultados...")
    if not resultados:
        print("  ✗ No hay datos para exportar.")
        return

    exportar(resultados)

    # ── Resumen ───────────────────────────────────────────────────────────
    dur = datetime.now() - inicio
    print(f"\n{'='*65}")
    print("PROCESO COMPLETADO")
    print(f"{'='*65}")
    print(f"  Municipios en nomenclator : {len(codigos)}")
    print(f"  Filas exportadas          : {len(resultados)}")
    print(f"  Sin datos en la API       : {len(sin_datos)}")
    print(f"  Con datos pero sin votos  : {len(sin_ganador)}")
    print(f"  Duración                  : {str(dur).split('.')[0]}")

    if sin_datos:
        log = BASE_DIR / "municipios_sin_datos.txt"
        with open(log, "w", encoding="utf-8") as f:
            for co in sin_datos:
                nom = municipios_nom.get(co, {})
                f.write(f"{co}\t{nom.get('nombre_depto','')}\t{nom.get('nombre','')}\n")
        print(f"\n  Lista de municipios sin datos → {log.name}")


if __name__ == "__main__":
    main()