"""
explorar_presidencial.py
================================================================================
PROPOSITO
--------------------------------------------------------------------------------
Explora la API de resultados de primera vuelta presidencial 2026 desde:
  https://resultados.registraduria.gov.co/

Descubierto via F12 en la página oficial:
  - config.json en: /json/web/config.json   (source="act", elec=9)
  - datos por territorio: /json/web/{codigo}.json  o  /json/ACT/9/{codigo}.json
  - nomenclator.json con la estructura de territorios

Este script:
  1. Lee config.json y nomenclator.json
  2. Prueba los patrones de URL para obtener datos de votos
  3. Descarga una muestra de departamentos para verificar estructura
  4. Genera un reporte JSON con los hallazgos

INSTALACION DE DEPENDENCIAS
--------------------------------------------------------------------------------
    pip install requests pandas

MODO DE USO
--------------------------------------------------------------------------------
    python explorar_presidencial.py
================================================================================
"""

import requests, json, time, os
from pathlib import Path
from datetime import datetime

BASE_WEB   = "https://resultados.registraduria.gov.co/json/web"
BASE_ACT   = "https://resultados.registraduria.gov.co/json/ACT"
ELEC_PRES  = "9"    # código de elección presidencial (de config.json)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept"    : "application/json, text/plain, */*",
    "Referer"   : "https://resultados.registraduria.gov.co/",
    "Origin"    : "https://resultados.registraduria.gov.co",
}

BASE_DIR = Path(os.path.dirname(os.path.abspath(__file__)))
PAUSA    = 0.3


def get(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200:
            return r
        return None
    except Exception as e:
        print(f"   Error [{url}]: {e}")
        return None


# ==============================================================================
# PASO 1: config.json y common.json
# ==============================================================================

def paso1_config():
    print("\n" + "-"*65)
    print("PASO 1 - Leyendo archivos de configuracion")
    print("-"*65)

    resultados = {}

    for nombre in ["config.json", "common.json", "notification.json"]:
        url = f"{BASE_WEB}/{nombre}"
        r   = get(url)
        if r:
            data = r.json()
            print(f"\n  {nombre}:")
            print(json.dumps(data, indent=2, ensure_ascii=False)[:600])
            resultados[nombre] = data
        else:
            print(f"  {nombre}: no disponible")
        time.sleep(PAUSA)

    return resultados


# ==============================================================================
# PASO 2: nomenclator.json — estructura de territorios
# ==============================================================================

def paso2_nomenclator():
    print("\n" + "-"*65)
    print("PASO 2 - Leyendo nomenclator.json")
    print("-"*65)

    # Probar ambas rutas conocidas
    for url in [
        f"{BASE_WEB}/nomenclator.json",
        f"{BASE_ACT}/{ELEC_PRES}/nomenclator.json",
        f"{BASE_ACT}/nomenclator.json",
    ]:
        r = get(url)
        if r:
            data = r.json()
            print(f"\n  URL: {url}")
            print(f"  Tipo: {type(data).__name__}")

            if isinstance(data, dict):
                print(f"  Claves: {list(data.keys())[:10]}")
                print(f"  JSON (primeros 800 chars):")
                print(json.dumps(data, ensure_ascii=False)[:800])

            elif isinstance(data, list):
                print(f"  Elementos: {len(data)}")
                print(f"  Primer elemento: {json.dumps(data[0], ensure_ascii=False)[:300]}")

            # Guardar para análisis
            ruta = BASE_DIR / "nomenclator_presidencial.json"
            with open(ruta, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"\n  Guardado en: nomenclator_presidencial.json")
            return data

        time.sleep(PAUSA)

    print("  nomenclator.json no encontrado en ninguna ruta.")
    return None


# ==============================================================================
# PASO 3: datos de votos — probar patrones de URL
# ==============================================================================

def paso3_datos_votos():
    print("\n" + "-"*65)
    print("PASO 3 - Probando patrones de URL para datos de votos")
    print("-"*65)

    # Códigos de prueba conocidos
    # 16001 = Bogotá (confirmado en network)
    # 0     = nacional
    # Códigos de departamento del preconteo: Amazonas=6000, Antioquia=100, etc.
    codigos_prueba = [
        ("Nacional",         "0"),
        ("Bogota D.C.",      "16001"),
        ("Antioquia",        "5000"),
        ("Valle del Cauca",  "76000"),
        ("Cundinamarca",     "25000"),
        ("Atlantico",        "8000"),
    ]

    patrones = [
        f"{BASE_WEB}/{{codigo}}.json",
        f"{BASE_ACT}/{ELEC_PRES}/{{codigo}}.json",
        f"{BASE_ACT}/PR/{{codigo}}.json",        # PR = Presidencia
        f"{BASE_ACT}/VP/{{codigo}}.json",        # VP = Vicepresidencia
        f"{BASE_WEB}/resultados/{{codigo}}.json",
    ]

    encontrados = {}

    for patron in patrones:
        url_prueba = patron.format(codigo="16001")  # Bogotá como prueba
        r = get(url_prueba)
        time.sleep(PAUSA)

        if r:
            data = r.json()
            print(f"\n  PATRON FUNCIONA: {patron}")
            print(f"  Tipo: {type(data).__name__}")
            if isinstance(data, dict):
                print(f"  Claves: {list(data.keys())[:10]}")
            print(f"  JSON (primeros 500 chars):")
            print(json.dumps(data, ensure_ascii=False)[:500])

            # Probar otros códigos con este patrón
            print(f"\n  Probando otros territorios con este patrón...")
            for nombre, codigo in codigos_prueba:
                url_c = patron.format(codigo=codigo)
                rc    = get(url_c)
                time.sleep(PAUSA)
                if rc:
                    dc = rc.json()
                    tam = len(json.dumps(dc))
                    print(f"    {nombre:<20} ({codigo}) -> OK  ({tam} bytes)")
                    encontrados[codigo] = {"nombre": nombre, "url": url_c, "data": dc}
                else:
                    print(f"    {nombre:<20} ({codigo}) -> sin datos")

            # Guardar muestra del primer resultado
            if encontrados:
                primer = list(encontrados.values())[0]
                ruta = BASE_DIR / "muestra_presidencial.json"
                with open(ruta, "w", encoding="utf-8") as f:
                    json.dump(primer["data"], f, ensure_ascii=False, indent=2)
                print(f"\n  Muestra guardada: muestra_presidencial.json")

            return patron, encontrados

        else:
            print(f"  Sin datos: {patron.format(codigo='...')}")

    return None, {}


# ==============================================================================
# PASO 4: estructura interna de los datos de votos
# ==============================================================================

def paso4_estructura(patron, encontrados):
    print("\n" + "-"*65)
    print("PASO 4 - Analizando estructura interna de los datos")
    print("-"*65)

    if not encontrados:
        print("  Sin datos para analizar.")
        return

    for codigo, info in list(encontrados.items())[:2]:
        data = info["data"]
        print(f"\n  Territorio: {info['nombre']} ({codigo})")
        print(f"  Tipo raiz: {type(data).__name__}")

        if isinstance(data, dict):
            for k, v in data.items():
                if isinstance(v, (dict, list)):
                    print(f"    {k}: {type(v).__name__}({len(v)})")
                    if isinstance(v, list) and len(v) > 0:
                        print(f"      Primer elemento: {json.dumps(v[0], ensure_ascii=False)[:200]}")
                else:
                    print(f"    {k}: {str(v)[:80]}")

        elif isinstance(data, list):
            print(f"  Total elementos: {len(data)}")
            if len(data) > 0:
                print(f"  Primer elemento:")
                print(json.dumps(data[0], ensure_ascii=False, indent=2)[:400])


# ==============================================================================
# FUNCION PRINCIPAL
# ==============================================================================

def main():
    print("=" * 65)
    print("EXPLORACION API PRESIDENCIAL 2026 - PRIMERA VUELTA")
    print("=" * 65)
    print(f"Base WEB : {BASE_WEB}")
    print(f"Base ACT : {BASE_ACT}")
    print(f"Eleccion : {ELEC_PRES} (presidencial)")

    config       = paso1_config()
    nomenclator  = paso2_nomenclator()
    patron, data = paso3_datos_votos()
    paso4_estructura(patron, data)

    # Reporte final
    reporte = {
        "fecha"      : datetime.now().isoformat(),
        "patron_url" : patron,
        "config"     : config,
        "territorios_con_datos": list(data.keys()) if data else [],
    }

    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = BASE_DIR / f"exploracion_presidencial_{ts}.json"
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(reporte, f, ensure_ascii=False, indent=2, default=str)

    print(f"\n{'='*65}")
    print("EXPLORACION COMPLETADA")
    print(f"{'='*65}")
    if patron:
        print(f"\nPatron de URL confirmado:")
        print(f"   {patron}")
        print(f"\nProximo paso: compartir muestra_presidencial.json para")
        print(f"construir el script de extraccion completo.")
    else:
        print("\nNo se encontro un patron de URL valido.")
        print("Comparte una captura de network con mas requests visibles.")
    print(f"\nReporte guardado: {ruta.name}")


if __name__ == "__main__":
    main()