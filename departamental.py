"""
extraer_presidencial_deptos.py
================================================================================
Extrae los resultados de primera vuelta presidencial 2026 a nivel departamental
desde la API de la Registraduría, estandariza con el Maestro de Municipios
de Esri Colombia y exporta un CSV/XLSX con un registro por departamento
(el candidato ganador) más las métricas electorales del territorio.

CAMPOS DE SALIDA
────────────────────────────────────────────────────────────────────────────────
  dpto_ccdgo             Código departamento Esri (2 dígitos)
  departamento           Nombre departamento (nomenclatura Esri)
  amb                    Código territorio API (2 dígitos)
  censo_electoral        Censo electoral total del departamento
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
  codpar                 Código partido ganador
  codcan                 Código candidato ganador
  cedula                 Cédula candidato ganador
  candidato              Nombre completo candidato ganador (presidente)
  vicepresidente         Nombre completo fórmula vicepresidencial
  votos_ganador          Votos del ganador (absoluto)
  porcentaje_ganador     Votos del ganador (%)

DEPENDENCIAS
────────────────────────────────────────────────────────────────────────────────
    pip install requests pandas openpyxl tqdm

USO
────────────────────────────────────────────────────────────────────────────────
    Coloca este script junto a Maestro_Municipios_Colombia.csv y ejecuta:
        python extraer_presidencial_deptos.py

    Si nomenclator_presidencial.json ya existe (generado por el script de
    municipios), se reutiliza. Si no, se descarga automáticamente.
================================================================================
"""

import requests
import json
import time
import sys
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
OUTPUT_CSV   = BASE_DIR / "presidencial_departamentos.csv"
OUTPUT_XLSX  = BASE_DIR / "presidencial_departamentos.xlsx"

PAUSA        = 0.35
SSL_VERIFY   = False

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept" : "application/json, text/plain, */*",
    "Referer": "https://resultados.registraduria.gov.co/",
    "Origin" : "https://resultados.registraduria.gov.co",
}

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
# PASO 1 — NOMENCLATOR: obtener todos los departamentos con su código co
# ─────────────────────────────────────────────────────────────────────────────

def cargar_departamentos_nomenclator() -> dict:
    """
    Lee el nomenclator (estructura plana amb[]) y devuelve:
        {co_api_depto: nombre_depto, ...}
    Incluye el nivel nacional (co="00") y todos los departamentos (l=2).
    Excluye consulados (co_api="88").
    """
    if NOMENCLATOR.exists():
        print("  Leyendo nomenclator local...")
        with open(NOMENCLATOR, encoding="utf-8") as f:
            data = json.load(f)
    else:
        print("  Descargando nomenclator...")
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
            sys.exit("  ✗ No se pudo obtener el nomenclator.")

    ambitos = data["amb"][0]["ambitos"]
    deptos  = {}

    for a in ambitos:
        l  = a.get("l")
        co = str(a.get("co", "")).strip()
        n  = a.get("n", "")

        if l == 1:                  # Nacional
            deptos["00"] = n
        elif l == 2 and co != "88": # Departamentos (excluir consulados)
            deptos[co] = n

    print(f"  Departamentos en nomenclator: {len(deptos)}")
    return deptos


def _norm_d(texto: str) -> str:
    """Mayúsculas sin tildes para comparación."""
    import unicodedata as _ud
    texto = str(texto).strip().upper()
    return "".join(
        c for c in _ud.normalize("NFD", texto)
        if _ud.category(c) != "Mn"
    )


def construir_mapeo_deptos_api(deptos_nom: dict, maestro_deptos: dict) -> dict:
    """
    Devuelve {co_api_depto: dpto_ccdgo_divipola}.
    Cruza por nombre de departamento.
    maestro_deptos = {dpto_ccdgo: {"departamento_esri", "departamento_registraduria"}}
    """
    mapeo = {}
    for co_api, nombre in deptos_nom.items():
        if co_api == "00":
            mapeo["00"] = "00"
            continue
        nombre_n = _norm_d(nombre)
        match = next(
            (cod for cod, m in maestro_deptos.items()
             if _norm_d(m["departamento_esri"]) == nombre_n
             or _norm_d(m["reg"]).startswith(nombre_n[:8])),
            None
        )
        if match:
            mapeo[co_api] = match
        else:
            print(f"  ⚠ Sin mapeo: co_api={co_api} nombre={nombre}")
    return mapeo


# ─────────────────────────────────────────────────────────────────────────────
# PASO 2 — MAESTRO: lookup dpto_ccdgo → nombre Esri
# ─────────────────────────────────────────────────────────────────────────────

def cargar_maestro_deptos() -> dict:
    """
    Devuelve {dpto_ccdgo (2 dígitos): {departamento_esri, reg}} 
    para cruzar con co_api del nomenclator por nombre.
    """
    if not MAESTRO_CSV.exists():
        sys.exit(f"  ✗ No se encontró {MAESTRO_CSV.name}.")

    df = pd.read_csv(MAESTRO_CSV, dtype=str, encoding="utf-8-sig").fillna("")
    lookup = {}
    for _, row in df.iterrows():
        cod = str(row["dpto_ccdgo"]).strip().zfill(2)
        esri = str(row["departamento_esri"]).strip()
        if cod and cod != "00" and esri:
            lookup.setdefault(cod, {
                "departamento_esri": esri,
                "reg": str(row["departamento_registraduria"]).strip(),
            })

    print(f"  Departamentos en maestro: {len(lookup)}")
    return lookup


# ─────────────────────────────────────────────────────────────────────────────
# PASO 3 — PARSEAR resultado departamental
# ─────────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────
# DICCIONARIO DE CANDIDATOS
# Clave: nombre en mayúsculas sin tildes tal como viene de la API
#        (NOMCAN + " " + APECAN  o  NOMCAN2 + " " + APECAN2)
# Valor: nombre estandarizado con tildes y capitalización correcta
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

    # ── Identificar ganador ───────────────────────────────────────────────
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
                  "candidato"       : "Votos en Blanco",
                  "votos"           : val("votblan"),
                  "porcentaje_votos": val("pvotblan")})

    filas.append({**fila_base,
                  "candidato"       : "Votos Nulos",
                  "votos"           : val("votnul"),
                  "porcentaje_votos": val("pvotnul")})

    filas.append({**fila_base,
                  "candidato"       : "Votos No Marcados",
                  "votos"           : val("votnma"),
                  "porcentaje_votos": val("pvotnma")})

    return filas


# ─────────────────────────────────────────────────────────────────────────────
# PASO 4 — ESTANDARIZAR
# ─────────────────────────────────────────────────────────────────────────────

def estandarizar(registro: dict, mapeo_deptos: dict, maestro_deptos: dict) -> dict:
    """
    Traduce co_api_depto → dpto_ccdgo_divipola → nombre Esri.
    """
    co_api = str(registro.get("amb", "")).strip()
    cod_div = mapeo_deptos.get(co_api, co_api)
    info = maestro_deptos.get(cod_div, {})
    nombre_esri = info.get("departamento_esri", "") if isinstance(info, dict) else info

    return {
        "dpto_ccdgo"  : cod_div,
        "departamento": nombre_esri,
        **{k: v for k, v in registro.items()},
    }


# ─────────────────────────────────────────────────────────────────────────────
# PASO 5 — EXPORTAR
# ─────────────────────────────────────────────────────────────────────────────

COLUMNAS = [
    "dpto_ccdgo", "departamento", "amb",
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
    df = df.sort_values("dpto_ccdgo", na_position="last")

    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
    print(f"  ✅ CSV  → {OUTPUT_CSV.name}  ({len(df)} filas)")

    with pd.ExcelWriter(OUTPUT_XLSX, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="departamentos")
        ws = writer.sheets["departamentos"]
        for col_letter in ["A", "C"]:   # dpto_ccdgo, amb
            for cell in ws[col_letter][1:]:
                cell.number_format = "@"
    print(f"  ✅ XLSX → {OUTPUT_XLSX.name}")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    inicio = datetime.now()
    print("=" * 65)
    print("EXTRACCIÓN PRESIDENCIAL 2026 — NIVEL DEPARTAMENTAL")
    print("=" * 65)

    # ── 1. Cargar nomenclator y maestro ──────────────────────────────────
    print("\n[1/4] Cargando nomenclator...")
    deptos_nom = cargar_departamentos_nomenclator()

    print("\n[2/4] Cargando maestro de departamentos Esri...")
    maestro_deptos = cargar_maestro_deptos()
    mapeo_deptos = construir_mapeo_deptos_api(deptos_nom, maestro_deptos)

    # Mostrar qué se va a consultar (excluir nacional del conteo)
    codigos_depto = sorted([co for co in deptos_nom.keys() if co != "00"])
    print(f"\n  Departamentos a consultar: {len(codigos_depto)}")
    print(f"  (+ nivel nacional 'co=00')")

    # ── 2. Descarga con barra de progreso ────────────────────────────────
    # Incluir nacional + todos los departamentos
    codigos_todos = ["00"] + codigos_depto

    print(f"\n[3/4] Descargando resultados de {len(codigos_todos)} territorios...\n")

    resultados  = []
    sin_datos   = []
    sin_ganador = []

    with tqdm(
        total=len(codigos_todos),
        desc="  Descargando",
        unit="depto",
        bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]",
        ncols=70,
    ) as barra:
        for co in codigos_todos:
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
                        if co == "00":
                            resultados.append({
                                "dpto_ccdgo"  : "00",
                                "departamento": "Nacional",
                                **{k: v for k, v in fila.items()},
                            })
                        else:
                            resultados.append(
                                estandarizar(fila, mapeo_deptos, maestro_deptos)
                            )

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
    print(f"  Territorios consultados   : {len(codigos_todos)}")
    print(f"  Filas exportadas          : {len(resultados)}")
    print(f"  Sin datos en la API       : {len(sin_datos)}")
    print(f"  Con datos pero sin votos  : {len(sin_ganador)}")
    print(f"  Duración                  : {str(dur).split('.')[0]}")

    if sin_datos:
        print(f"\n  Territorios sin datos:")
        for co in sin_datos:
            print(f"    {co} — {deptos_nom.get(co, '?')}")


if __name__ == "__main__":
    main()