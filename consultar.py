"""
inventario_campos_presidencial.py
================================================================================
PROPÓSITO
--------------------------------------------------------------------------------
Hace un inventario exhaustivo de TODOS los campos disponibles en la API de
resultados presidenciales 2026, tomando como muestra una selección representativa
de municipios (urbanos, rurales, consulados, municipios pequeños, ETIS).

Por cada campo encontrado en el JSON documenta:
  - Ruta completa (ej: totales.act.votant)
  - Tipo de dato
  - Valores de ejemplo
  - Frecuencia (aparece en X de Y territorios muestreados)
  - Si es constante o variable entre territorios

Al final genera:
  - inventario_campos.json     → estructura completa con metadatos por campo
  - inventario_campos.csv      → tabla plana para revisar en Excel/Sheets
  - inventario_campos.md       → reporte legible con hallazgos y conclusiones

DEPENDENCIAS
--------------------------------------------------------------------------------
    pip install requests pandas

USO
--------------------------------------------------------------------------------
    python inventario_campos_presidencial.py
================================================================================
"""

import requests
import json
import time
import os
import csv
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# ─────────────────────────────────────────────────────────────
# CONFIGURACIÓN
# ─────────────────────────────────────────────────────────────

BASE_ACT   = "https://resultados.registraduria.gov.co/json/ACT/PR"
BASE_DIR   = Path(os.path.dirname(os.path.abspath(__file__)))
PAUSA      = 0.4   # segundos entre requests (respetar el servidor)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept"    : "application/json, text/plain, */*",
    "Referer"   : "https://resultados.registraduria.gov.co/",
    "Origin"    : "https://resultados.registraduria.gov.co",
}

# ─────────────────────────────────────────────────────────────
# MUESTRA DE TERRITORIOS — cubre distintos perfiles
# ─────────────────────────────────────────────────────────────
# Formato: (descripcion, codigo_co)
# Nivel municipal = 5 dígitos; departamental = 2 dígitos + "000"
# ─────────────────────────────────────────────────────────────

MUESTRA = [
    # ── Grandes ciudades ────────────────────────────────────
    ("Bogotá D.C.",             "16001"),
    ("Medellín",                "05001"),
    ("Cali",                    "76001"),
    ("Barranquilla",            "08001"),
    ("Cartagena",               "13001"),
    ("Bucaramanga",             "68001"),
    ("Cúcuta",                  "54001"),
    ("Pereira",                 "66001"),
    ("Manizales",               "17001"),
    ("Ibagué",                  "73001"),

    # ── Capitales medianas ──────────────────────────────────
    ("Pasto",                   "52001"),
    ("Montería",                "23001"),
    ("Armenia",                 "63001"),
    ("Popayán",                 "19001"),
    ("Valledupar",              "20001"),
    ("Neiva",                   "41001"),
    ("Santa Marta",             "47001"),
    ("Villavicencio",           "50001"),
    ("Riohacha",                "44001"),
    ("Sincelejo",               "70001"),
    ("Florencia",               "18001"),
    ("Tunja",                   "15001"),
    ("Yopal",                   "85001"),
    ("Mocoa",                   "86001"),
    ("Arauca",                  "81001"),
    ("San José del Guaviare",   "95001"),
    ("Leticia",                 "91001"),
    ("Puerto Inírida",          "94001"),
    ("Mitú",                    "97001"),
    ("Puerto Carreño",          "99001"),
    ("Quibdó",                  "27001"),

    # ── Municipios rurales / pequeños ───────────────────────
    ("El Encanto (Amazonas)",   "91263"),
    ("La Pedrera (Amazonas)",   "91405"),
    ("Morichal / Papunagua",    "95200"),   # código especial Vaupés
    ("Puerto Alegría (Amazonas)","91530"),

    # ── Municipios con peso político ────────────────────────
    ("Bello (Antioquia)",       "05088"),
    ("Soacha (Cundinamarca)",   "25754"),
    ("Soledad (Atlántico)",     "08758"),
    ("Itagüí (Antioquia)",      "05360"),

    # ── Niveles departamentales (para comparar estructura) ──
    ("Departamento Antioquia",  "05000"),
    ("Departamento Valle",      "76000"),
    ("Departamento Bogotá",     "16000"),
    ("Departamento Amazonas",   "91000"),

    # ── Nacional ────────────────────────────────────────────
    ("Nacional",                "00"),

    # ── Consulados ──────────────────────────────────────────
    ("Consulados (nivel)",      "88000"),
    ("Estados Unidos",          "88360"),
    ("Venezuela",               "88780"),
    ("España",                  "88724"),
    ("Ecuador",                 "88218"),
    ("México",                  "88484"),
]


# ─────────────────────────────────────────────────────────────
# UTILIDADES
# ─────────────────────────────────────────────────────────────

def get_json(codigo: str) -> dict | None:
    """Descarga el JSON de resultados para un código de territorio."""
    url = f"{BASE_ACT}/{codigo}.json"
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception as e:
        print(f"   ⚠ Error [{codigo}]: {e}")
        return None


def tipo_simple(valor) -> str:
    """Devuelve el tipo de un valor de forma legible."""
    if valor is None:
        return "null"
    if isinstance(valor, bool):
        return "bool"
    if isinstance(valor, int):
        return "int"
    if isinstance(valor, float):
        return "float"
    if isinstance(valor, str):
        return "str"
    if isinstance(valor, list):
        return f"list[{len(valor)}]"
    if isinstance(valor, dict):
        return f"dict[{len(valor)} keys]"
    return type(valor).__name__


def truncar(valor, max_len=60) -> str:
    """Representación corta de un valor para los ejemplos."""
    s = str(valor)
    return s[:max_len] + "…" if len(s) > max_len else s


# ─────────────────────────────────────────────────────────────
# APLANADOR RECURSIVO
# ─────────────────────────────────────────────────────────────

def aplanar(obj, prefijo="", registro=None):
    """
    Recorre recursivamente el JSON y extrae:
      registro[ruta] = {tipo, ejemplos, apariciones}

    Para listas de dicts hace la expansión con índice 0 (estructura de la lista)
    y también registra la longitud de la lista.
    """
    if registro is None:
        registro = {}

    if isinstance(obj, dict):
        for clave, valor in obj.items():
            ruta = f"{prefijo}.{clave}" if prefijo else clave
            if ruta not in registro:
                registro[ruta] = {
                    "tipo"      : tipo_simple(valor),
                    "ejemplos"  : [],
                    "apariciones": 0,
                }
            registro[ruta]["apariciones"] += 1

            # Guardar hasta 3 ejemplos de valores escalares
            if not isinstance(valor, (dict, list)):
                ejemplos = registro[ruta]["ejemplos"]
                if truncar(valor) not in ejemplos and len(ejemplos) < 3:
                    ejemplos.append(truncar(valor))

            # Recursión
            if isinstance(valor, dict):
                aplanar(valor, ruta, registro)
            elif isinstance(valor, list):
                # Registrar la longitud de la lista también
                ruta_len = f"{ruta}.__len__"
                if ruta_len not in registro:
                    registro[ruta_len] = {
                        "tipo"      : "int (longitud lista)",
                        "ejemplos"  : [],
                        "apariciones": 0,
                    }
                registro[ruta_len]["apariciones"] += 1
                ejemplos_len = registro[ruta_len]["ejemplos"]
                val_len = str(len(valor))
                if val_len not in ejemplos_len and len(ejemplos_len) < 5:
                    ejemplos_len.append(val_len)

                # Entrar en el primer elemento si es dict
                if len(valor) > 0 and isinstance(valor[0], dict):
                    aplanar(valor[0], f"{ruta}[0]", registro)
                elif len(valor) > 0 and isinstance(valor[0], list):
                    if len(valor[0]) > 0 and isinstance(valor[0][0], dict):
                        aplanar(valor[0][0], f"{ruta}[0][0]", registro)

    elif isinstance(obj, list):
        if len(obj) > 0 and isinstance(obj[0], dict):
            aplanar(obj[0], prefijo, registro)

    return registro


# ─────────────────────────────────────────────────────────────
# ANÁLISIS DE CONSISTENCIA
# ─────────────────────────────────────────────────────────────

def analizar_consistencia(todos_registros: list[dict], total: int) -> dict:
    """
    Dado N registros aplanados (uno por territorio),
    fusiona en un único inventario con métricas de frecuencia.
    """
    inventario = {}

    for reg in todos_registros:
        for ruta, meta in reg.items():
            if ruta not in inventario:
                inventario[ruta] = {
                    "tipo"          : meta["tipo"],
                    "apariciones"   : 0,
                    "total_muestra" : total,
                    "frecuencia_pct": 0.0,
                    "ejemplos"      : [],
                    "constante"     : None,   # se calculará después
                }
            inv = inventario[ruta]
            inv["apariciones"] += meta["apariciones"]

            # Acumular ejemplos únicos
            for ej in meta["ejemplos"]:
                if ej not in inv["ejemplos"] and len(inv["ejemplos"]) < 5:
                    inv["ejemplos"].append(ej)

    # Calcular frecuencia y detectar campos constantes
    for ruta, inv in inventario.items():
        inv["frecuencia_pct"] = round(inv["apariciones"] / total * 100, 1)
        inv["constante"] = len(inv["ejemplos"]) == 1

    return inventario


# ─────────────────────────────────────────────────────────────
# GENERACIÓN DE REPORTES
# ─────────────────────────────────────────────────────────────

def guardar_json(inventario: dict, total: int, datos_brutos: list):
    ruta = BASE_DIR / "inventario_campos.json"
    salida = {
        "generado"       : datetime.now().isoformat(),
        "total_muestra"  : total,
        "total_campos"   : len(inventario),
        "base_url"       : BASE_ACT,
        "inventario"     : inventario,
    }
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)
    print(f"  → inventario_campos.json  ({len(inventario)} campos)")
    return ruta


def guardar_csv(inventario: dict):
    ruta = BASE_DIR / "inventario_campos.csv"
    campos_orden = sorted(inventario.keys())
    with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "ruta", "tipo", "apariciones", "frecuencia_pct",
            "constante", "ejemplos"
        ])
        writer.writeheader()
        for ruta_campo in campos_orden:
            m = inventario[ruta_campo]
            writer.writerow({
                "ruta"           : ruta_campo,
                "tipo"           : m["tipo"],
                "apariciones"    : m["apariciones"],
                "frecuencia_pct" : m["frecuencia_pct"],
                "constante"      : m["constante"],
                "ejemplos"       : " | ".join(str(e) for e in m["ejemplos"]),
            })
    print(f"  → inventario_campos.csv")
    return ruta


def guardar_markdown(inventario: dict, total: int, muestras_ok: list):
    """
    Genera un reporte .md con secciones temáticas agrupadas por prefijo.
    """
    ruta = BASE_DIR / "inventario_campos.md"

    # Agrupar por prefijo raíz
    grupos = defaultdict(dict)
    for ruta_campo, meta in sorted(inventario.items()):
        prefijo_raiz = ruta_campo.split(".")[0].split("[")[0]
        grupos[prefijo_raiz][ruta_campo] = meta

    ahora = datetime.now().strftime("%Y-%m-%d %H:%M")

    with open(ruta, "w", encoding="utf-8") as f:
        f.write(f"# Inventario de campos — API Presidencial 2026\n\n")
        f.write(f"**Generado:** {ahora}  \n")
        f.write(f"**Base URL:** `{BASE_ACT}/{{codigo}}.json`  \n")
        f.write(f"**Territorios muestreados:** {total}  \n")
        f.write(f"**Total campos encontrados:** {len(inventario)}  \n\n")
        f.write("---\n\n")

        # Territorios de la muestra
        f.write("## Territorios muestreados\n\n")
        f.write("| Descripción | Código | Datos |\n")
        f.write("|---|---|---|\n")
        for desc, codigo, ok in muestras_ok:
            estado = "✅" if ok else "❌ sin datos"
            f.write(f"| {desc} | `{codigo}` | {estado} |\n")
        f.write("\n---\n\n")

        # Inventario por grupo
        f.write("## Campos por sección\n\n")

        for grupo, campos in sorted(grupos.items()):
            f.write(f"### `{grupo}`\n\n")
            f.write("| Campo | Tipo | Frec. % | Constante | Ejemplos |\n")
            f.write("|---|---|---|---|---|\n")
            for ruta_campo, meta in sorted(campos.items()):
                ejemplos_str = " · ".join(str(e) for e in meta["ejemplos"])
                constante_str = "✓" if meta["constante"] else ""
                f.write(
                    f"| `{ruta_campo}` "
                    f"| {meta['tipo']} "
                    f"| {meta['frecuencia_pct']}% "
                    f"| {constante_str} "
                    f"| {ejemplos_str} |\n"
                )
            f.write("\n")

        # Resumen de hallazgos
        f.write("---\n\n")
        f.write("## Resumen de hallazgos\n\n")

        siempre_presentes = [
            r for r, m in inventario.items()
            if m["frecuencia_pct"] >= 90 and "__len__" not in r
        ]
        opcionales = [
            r for r, m in inventario.items()
            if m["frecuencia_pct"] < 90 and "__len__" not in r
        ]
        constantes = [
            r for r, m in inventario.items()
            if m["constante"] and "__len__" not in r
        ]

        f.write(f"- **Campos siempre presentes (≥90%):** {len(siempre_presentes)}\n")
        f.write(f"- **Campos opcionales (<90%):** {len(opcionales)}\n")
        f.write(f"- **Campos con valor constante:** {len(constantes)}\n\n")

        f.write("### Campos siempre presentes\n")
        for r in sorted(siempre_presentes):
            m = inventario[r]
            f.write(f"- `{r}` — {m['tipo']} — ejemplos: {', '.join(str(e) for e in m['ejemplos'])}\n")

        if opcionales:
            f.write("\n### Campos opcionales (aparecen en algunos territorios)\n")
            for r in sorted(opcionales):
                m = inventario[r]
                f.write(
                    f"- `{r}` — {m['frecuencia_pct']}% — "
                    f"ejemplos: {', '.join(str(e) for e in m['ejemplos'])}\n"
                )

    print(f"  → inventario_campos.md")
    return ruta


# ─────────────────────────────────────────────────────────────
# ANÁLISIS ADICIONAL: campos de totales en profundidad
# ─────────────────────────────────────────────────────────────

def analizar_totales_profundo(datos_con_codigo: list[tuple[str, str, dict]]):
    """
    Hace un análisis específico de la sección `totales` para entender
    exactamente qué métricas electorales están disponibles.
    """
    print("\n" + "─"*65)
    print("ANÁLISIS PROFUNDO — sección 'totales'")
    print("─"*65)

    campos_totales = defaultdict(list)

    for desc, codigo, data in datos_con_codigo:
        totales = data.get("totales", {})
        for nivel, sub in totales.items():         # act, hist, etc.
            if isinstance(sub, dict):
                for campo, valor in sub.items():
                    clave = f"totales.{nivel}.{campo}"
                    campos_totales[clave].append({
                        "territorio": desc,
                        "codigo"    : codigo,
                        "valor"     : valor,
                    })

    print(f"\n  Campos en 'totales' encontrados: {len(campos_totales)}\n")
    for campo, ocurrencias in sorted(campos_totales.items()):
        ejemplos = [str(o["valor"]) for o in ocurrencias[:3]]
        print(f"  {campo:<45} | {len(ocurrencias):>3} territorios | ej: {', '.join(ejemplos)}")

    return campos_totales


def analizar_historico(datos_con_codigo: list[tuple[str, str, dict]]):
    """
    Analiza el campo `historico` (si existe) — puede contener
    resultados de elecciones anteriores u otras métricas temporales.
    """
    print("\n" + "─"*65)
    print("ANÁLISIS — sección 'historico'")
    print("─"*65)

    con_historico = [
        (desc, codigo, data)
        for desc, codigo, data in datos_con_codigo
        if "historico" in data and data["historico"]
    ]

    print(f"  Territorios con 'historico' no vacío: {len(con_historico)} / {len(datos_con_codigo)}")

    if con_historico:
        desc, codigo, data = con_historico[0]
        hist = data["historico"]
        print(f"\n  Muestra ({desc} / {codigo}):")
        print(f"  Tipo: {tipo_simple(hist)}")
        if isinstance(hist, list) and len(hist) > 0:
            print(f"  Longitud: {len(hist)}")
            print(f"  Primer elemento:")
            print(json.dumps(hist[0], ensure_ascii=False, indent=4)[:600])
        elif isinstance(hist, dict):
            print(json.dumps(hist, ensure_ascii=False, indent=4)[:600])


def analizar_camaras(datos_con_codigo: list[tuple[str, str, dict]]):
    """
    Analiza la sección `camaras` en profundidad — aquí están los votos
    por candidato. Busca todos los sub-campos disponibles.
    """
    print("\n" + "─"*65)
    print("ANÁLISIS PROFUNDO — sección 'camaras' (candidatos)")
    print("─"*65)

    campos_can = defaultdict(list)

    for desc, codigo, data in datos_con_codigo:
        camaras = data.get("camaras", [])
        if not isinstance(camaras, list) or len(camaras) == 0:
            continue

        for camara in camaras:
            partotabla = camara.get("partotabla", [])
            for partido in partotabla:
                act = partido.get("act", {})
                for campo_par, val_par in act.items():
                    if campo_par != "cantotabla":
                        clave = f"camaras[].partotabla[].act.{campo_par}"
                        campos_can[clave].append(truncar(val_par))

                cantotabla = act.get("cantotabla", [])
                for candidato in cantotabla:
                    for campo_can, val_can in candidato.items():
                        clave = f"camaras[].partotabla[].act.cantotabla[].{campo_can}"
                        campos_can[clave].append(truncar(val_can))

    print(f"\n  Campos en 'camaras' encontrados: {len(campos_can)}\n")
    for campo, valores in sorted(campos_can.items()):
        unicos = list(dict.fromkeys(valores))[:4]
        print(f"  {campo:<65} | ej: {', '.join(unicos)}")


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────

def main():
    print("=" * 65)
    print("INVENTARIO DE CAMPOS — API PRESIDENCIAL 2026")
    print("=" * 65)
    print(f"  Base URL : {BASE_ACT}/{{codigo}}.json")
    print(f"  Muestra  : {len(MUESTRA)} territorios")
    print(f"  Pausa    : {PAUSA}s entre requests")
    print()

    todos_registros    = []
    datos_con_codigo   = []   # (desc, codigo, data)  para análisis profundo
    muestras_estado    = []   # (desc, codigo, ok)    para el reporte

    # ── Descarga y aplanado ──────────────────────────────────
    for i, (desc, codigo) in enumerate(MUESTRA, 1):
        print(f"  [{i:>2}/{len(MUESTRA)}] {desc:<35} ({codigo}) ", end="", flush=True)
        data = get_json(codigo)
        time.sleep(PAUSA)

        if data:
            print(f"✅  ({len(json.dumps(data))} bytes)")
            reg = aplanar(data)
            todos_registros.append(reg)
            datos_con_codigo.append((desc, codigo, data))
            muestras_estado.append((desc, codigo, True))
        else:
            print("❌  sin datos")
            muestras_estado.append((desc, codigo, False))

    total_ok = len(todos_registros)
    print(f"\n  Territorios con datos: {total_ok} / {len(MUESTRA)}")

    if total_ok == 0:
        print("\n  ✗ No se obtuvo ningún dato. Verifica conectividad y la URL base.")
        return

    # ── Inventario consolidado ───────────────────────────────
    print("\n" + "─"*65)
    print("Consolidando inventario...")
    inventario = analizar_consistencia(todos_registros, total_ok)
    print(f"  Total de rutas/campos únicos: {len(inventario)}")

    # ── Análisis profundos por sección ───────────────────────
    analizar_totales_profundo(datos_con_codigo)
    analizar_historico(datos_con_codigo)
    analizar_camaras(datos_con_codigo)

    # ── Guardar archivos ─────────────────────────────────────
    print("\n" + "─"*65)
    print("Guardando archivos de salida...")
    guardar_json(inventario, total_ok, datos_con_codigo)
    guardar_csv(inventario)
    guardar_markdown(inventario, total_ok, muestras_estado)

    # ── Resumen en consola ───────────────────────────────────
    print("\n" + "="*65)
    print("INVENTARIO COMPLETADO")
    print("="*65)

    siempre = sum(
        1 for m in inventario.values()
        if m["frecuencia_pct"] >= 90 and "__len__" not in list(inventario.keys())[0]
    )
    print(f"\n  Campos encontrados   : {len(inventario)}")
    print(f"  Archivos generados:")
    print(f"    - inventario_campos.json  (datos completos)")
    print(f"    - inventario_campos.csv   (tabla para Excel/Sheets)")
    print(f"    - inventario_campos.md    (reporte con hallazgos)")

    print(f"\n  Rutas de campo raíz encontradas:")
    raices = sorted(set(
        k.split(".")[0].split("[")[0]
        for k in inventario.keys()
    ))
    for r in raices:
        n = sum(1 for k in inventario if k.split(".")[0].split("[")[0] == r)
        print(f"    {r:<20} → {n} sub-campos")


if __name__ == "__main__":
    main()