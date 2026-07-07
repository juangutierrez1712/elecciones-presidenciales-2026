"""
verificar_granularidad_presidencial.py
================================================================================
Verifica si la Registraduría publicó datos presidenciales a nivel de puesto
de votación tras el cierre de escrutinios.

Comprueba tres cosas:
  1. Nivel de detalle en la API actual (ACT/PR) — ¿llegó a puestos?
  2. Patrones de URL alternativos que podrían tener datos por puesto
  3. Si el campo `historico` o alguna sección nueva del JSON
     contiene datos desagregados por mesa o puesto

SALIDA
  - Reporte en consola con hallazgos
  - verificar_granularidad.json  con el detalle completo

USO
    python verificar_granularidad_presidencial.py
================================================================================
"""

import requests
import json
import time
from pathlib import Path
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURACIÓN
# ─────────────────────────────────────────────────────────────────────────────

BASE_DIR  = Path(__file__).parent
PAUSA     = 0.4
SSL_VERIFY = False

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

# Municipios de prueba representativos (código API)
# Bogotá, Medellín, Leticia (municipio pequeño), Mitú (remoto)
MUNICIPIOS_PRUEBA = [
    ("Bogotá D.C.",  "16001"),
    ("Medellín",     "05001"),
    ("Cartagena",    "13001"),
    ("Leticia",      "60001"),
    ("Mitú",         "68001"),
]

# ─────────────────────────────────────────────────────────────────────────────

def get(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=12, verify=SSL_VERIFY)
        return r if r.status_code == 200 else None
    except Exception as e:
        return None


def separador(titulo=""):
    print("\n" + "─" * 65)
    if titulo:
        print(titulo)
    print("─" * 65)


# ─────────────────────────────────────────────────────────────────────────────
# VERIFICACIÓN 1 — ¿El JSON municipal tiene secciones nuevas de puestos?
# ─────────────────────────────────────────────────────────────────────────────

def verificar_json_municipal():
    separador("1. Estructura actual del JSON municipal")

    hallazgos = {}

    for nombre, co in MUNICIPIOS_PRUEBA:
        url  = f"https://resultados.registraduria.gov.co/json/ACT/PR/{co}.json"
        r    = get(url)
        time.sleep(PAUSA)

        if not r:
            print(f"  {nombre:<20} → sin datos")
            continue

        data = r.json()
        claves_raiz = list(data.keys())
        print(f"\n  {nombre} ({co})")
        print(f"    Claves raíz: {claves_raiz}")

        # Buscar cualquier clave que sugiera puestos/mesas/zonas
        palabras_clave = ["puesto", "mesa", "zona", "pues", "mes", "zon",
                          "pst", "detalle", "desglose", "granular"]
        for clave in claves_raiz:
            if any(p in clave.lower() for p in palabras_clave):
                print(f"    ⭐ CLAVE RELEVANTE: '{clave}' → {type(data[clave]).__name__}")

        # Ver si `historico` tiene datos útiles de mesas
        hist = data.get("historico", [])
        if hist and isinstance(hist, list) and len(hist) > 0:
            campos_hist = list(hist[0].keys()) if isinstance(hist[0], dict) else []
            print(f"    historico: {len(hist)} entradas, campos: {campos_hist}")

        # Ver si `totales` tiene subcampos de mesas
        tot = data.get("totales", {}).get("act", {})
        campos_mesas = {k: v for k, v in tot.items() if "mes" in k.lower()}
        if campos_mesas:
            print(f"    Campos de mesas en totales: {campos_mesas}")

        hallazgos[co] = {
            "claves_raiz": claves_raiz,
            "historico_len": len(hist) if isinstance(hist, list) else 0,
            "campos_mesas_totales": campos_mesas,
        }

    return hallazgos


# ─────────────────────────────────────────────────────────────────────────────
# VERIFICACIÓN 2 — Patrones de URL alternativos para puestos/mesas
# ─────────────────────────────────────────────────────────────────────────────

def verificar_urls_alternativas():
    separador("2. Patrones de URL alternativos (puestos/mesas)")

    # Co de Bogotá en la API = 16001
    co_mpio = "16001"
    # Puestos hipotéticos: código municipio + código puesto
    # En el sistema del Congreso los puestos tienen 6 dígitos (mpio 5 + puesto 1-3 dígitos)
    puestos_prueba = ["160010001", "160010002", "160010010", "160011001"]
    zonas_prueba   = ["160011", "160012", "160013"]   # municipio + zona

    bases = [
        "https://resultados.registraduria.gov.co/json/ACT/PR",
        "https://resultados.registraduria.gov.co/json/ACT/PR/puestos",
        "https://resultados.registraduria.gov.co/json/ACT/PR/mesas",
        "https://resultados.registraduria.gov.co/json/web/PR",
        "https://resultados.registraduria.gov.co/json/web",
    ]

    # Probar puestos directamente
    print("\n  Probando códigos de puesto (formato municipio+puesto):")
    for p in puestos_prueba:
        for base in bases[:2]:
            url = f"{base}/{p}.json"
            r   = get(url)
            time.sleep(PAUSA)
            if r:
                data = r.json()
                print(f"  ✅ ENCONTRADO: {url}")
                print(f"     Claves: {list(data.keys())[:8]}")
                return True, url, data

        print(f"    {p} → sin datos")

    # Probar zonas
    print("\n  Probando códigos de zona (municipio+zona):")
    for z in zonas_prueba:
        url = f"https://resultados.registraduria.gov.co/json/ACT/PR/{z}.json"
        r   = get(url)
        time.sleep(PAUSA)
        if r:
            data = r.json()
            print(f"  ✅ ENCONTRADO: {url}")
            print(f"     Claves: {list(data.keys())[:8]}")
            return True, url, data
        print(f"    zona {z} → sin datos")

    print("\n  No se encontraron datos por puesto o zona en estos patrones.")
    return False, None, None


# ─────────────────────────────────────────────────────────────────────────────
# VERIFICACIÓN 3 — Plataformas alternativas de la Registraduría
# ─────────────────────────────────────────────────────────────────────────────

def verificar_plataformas_alternativas():
    separador("3. Plataformas alternativas de la Registraduría")

    # Plataformas conocidas que podrían tener más detalle
    urls_prueba = [
        # Escrutinios del Congreso (ya conocida, tiene nivel mesa)
        ("API Escrutinios Congreso — comisiones",
         "https://api-escrutinioscongreso2026.registraduria.gov.co/esc/v1/comisiones/general/1"),

        # ¿Existe una API de escrutinios presidencial equivalente?
        ("API Escrutinios Presidencial — hipotética",
         "https://api-escrutiniospresidencial2026.registraduria.gov.co/esc/v1/comisiones/general/1"),

        ("API Escrutinios Presidencial — variante",
         "https://api-escrutinios2026.registraduria.gov.co/esc/v1/comisiones/general/1"),

        # Plataforma de resultados — otros endpoints
        ("Resultados — config.json",
         "https://resultados.registraduria.gov.co/json/web/config.json"),

        ("Resultados — índice puestos",
         "https://resultados.registraduria.gov.co/json/ACT/PR/puestos.json"),

        ("Resultados — índice zonas",
         "https://resultados.registraduria.gov.co/json/ACT/PR/zonas.json"),

        ("Resultados — detalle Bogotá zona 1",
         "https://resultados.registraduria.gov.co/json/ACT/PR/1600111.json"),
    ]

    encontrados = []
    for descripcion, url in urls_prueba:
        r = get(url)
        time.sleep(PAUSA)
        estado = "✅" if r else "❌"
        print(f"  {estado} {descripcion}")
        if r:
            try:
                data = r.json()
                claves = list(data.keys()) if isinstance(data, dict) else f"lista[{len(data)}]"
                print(f"     → Claves: {claves}")
                encontrados.append({"url": url, "descripcion": descripcion, "claves": str(claves)})
            except Exception:
                print(f"     → Respuesta no es JSON ({len(r.content)} bytes)")

    return encontrados


# ─────────────────────────────────────────────────────────────────────────────
# VERIFICACIÓN 4 — Estado del escrutinio (¿terminó?)
# ─────────────────────────────────────────────────────────────────────────────

def verificar_estado_escrutinio():
    separador("4. Estado del escrutinio — ¿mesas al 100%?")

    print("\n  Revisando porcentaje de mesas escrutadas en muestra...")
    todos_100 = True

    for nombre, co in MUNICIPIOS_PRUEBA:
        url  = f"https://resultados.registraduria.gov.co/json/ACT/PR/{co}.json"
        r    = get(url)
        time.sleep(PAUSA)
        if not r:
            print(f"  {nombre:<20} → sin datos")
            continue

        data = r.json()
        tot  = data.get("totales", {}).get("act", {})
        mesesc  = tot.get("mesesc", "?")
        metota  = tot.get("metota", "?")
        pmesesc = tot.get("pmesesc", "?")
        print(f"  {nombre:<20} → mesas escrutadas: {mesesc}/{metota}  ({pmesesc})")
        if pmesesc != "100%":
            todos_100 = False

    if todos_100:
        print("\n  ✅ Todas las mesas de la muestra están al 100% escrutadas.")
    else:
        print("\n  ⚠  Algunas mesas no están al 100% — escrutinio puede estar incompleto.")

    # Nacional
    r = get("https://resultados.registraduria.gov.co/json/ACT/PR/00.json")
    if r:
        data = r.json()
        tot  = data.get("totales", {}).get("act", {})
        print(f"\n  NACIONAL → mesas: {tot.get('mesesc','?')}/{tot.get('metota','?')}  ({tot.get('pmesesc','?')})")
    return todos_100


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    print("=" * 65)
    print("VERIFICACIÓN DE GRANULARIDAD — PRESIDENCIAL 2026")
    print("=" * 65)
    print(f"  Fecha/hora : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Fuente     : resultados.registraduria.gov.co (ACT = escrutinio oficial)")
    print()
    print("  NOTA: Los datos de la API ACT/PR corresponden al ESCRUTINIO")
    print("  OFICIAL (actas escrutadas), NO al preconteo.")

    hallazgos_muni   = verificar_json_municipal()
    hay_puestos, url_puestos, data_puestos = verificar_urls_alternativas()
    alternativas     = verificar_plataformas_alternativas()
    escrutinio_100   = verificar_estado_escrutinio()

    # ── Conclusiones ─────────────────────────────────────────────────────
    separador("CONCLUSIONES")
    print()

    print(f"  1. TIPO DE DATOS: Escrutinio oficial (ACT), no preconteo.")
    print()

    if escrutinio_100:
        print(f"  2. ESTADO: Escrutinio al 100% en la muestra verificada.")
    else:
        print(f"  2. ESTADO: Escrutinio AÚN NO al 100% en algunos territorios.")
    print()

    if hay_puestos:
        print(f"  3. PUESTOS: ✅ SÍ hay datos a nivel de puesto de votación.")
        print(f"     URL encontrada: {url_puestos}")
    else:
        print(f"  3. PUESTOS: ❌ NO se encontraron datos a nivel de puesto")
        print(f"     de votación en la API actual.")
        print(f"     La granularidad disponible es MUNICIPAL.")
        if alternativas:
            print(f"\n     Plataformas alternativas con respuesta:")
            for a in alternativas:
                print(f"       - {a['descripcion']}")
                print(f"         {a['url']}")

    # Guardar reporte
    reporte = {
        "fecha"              : datetime.now().isoformat(),
        "tipo_datos"         : "Escrutinio oficial (ACT) — NO preconteo",
        "escrutinio_al_100"  : escrutinio_100,
        "hay_datos_puestos"  : hay_puestos,
        "url_puestos"        : url_puestos,
        "plataformas_activas": alternativas,
    }
    ruta = BASE_DIR / "verificar_granularidad.json"
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(reporte, f, ensure_ascii=False, indent=2)

    print(f"\n  Reporte guardado: verificar_granularidad.json")
    print("=" * 65)


if __name__ == "__main__":
    main()