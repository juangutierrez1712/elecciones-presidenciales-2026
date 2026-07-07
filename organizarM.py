import pandas as pd
from pathlib import Path

archivo = "presidencial_municipios.csv"

df = pd.read_csv(archivo, dtype=str)

df = df.fillna("")

resultado = []

for mpio, grupo in df.groupby(["dpto_ccdgo", "mpio_ccdgo"]):

    fila_base = grupo.iloc[0]

    votos_validos = fila_base["votos_validos"]
    abstencion = fila_base["abstencion"]
    porcentaje_abstencion = fila_base["porcentaje_abstencion"]
    porcentaje_votos = fila_base["porcentaje_votantes"]

    blancos = grupo.loc[
        grupo["candidato"].str.contains(
            "blanco",
            case=False,
            na=False
        ),
        "votos"
    ]

    nulos = grupo.loc[
        grupo["candidato"].str.contains(
            "nulo",
            case=False,
            na=False
        ),
        "votos"
    ]

    votos_blancos = blancos.iloc[0] if len(blancos) else "0"
    votos_nulos = nulos.iloc[0] if len(nulos) else "0"

    resultado.append({
        "departamento": fila_base["departamento"],
        "municipio": fila_base["municipio"],
        "codigo_departamento": fila_base["dpto_ccdgo"],
        "codigo_municipio": fila_base["mpio_ccdgo"],
        "votos_validos": votos_validos,
        "votos_blancos": votos_blancos,
        "votos_nulos": votos_nulos,
        "abstencion": abstencion,
        "porcentaje_abstencion": porcentaje_abstencion,
        "porcentaje_votos": porcentaje_votos
    })

salida = pd.DataFrame(resultado)

salida.to_csv(
    "resumen_municipios.csv",
    index=False,
    encoding="utf-8-sig"
)

print(f"Municipios procesados: {len(salida)}")