# Pipeline Electoral Colombia 2026 — Primera Vuelta Presidencial

Extracción, estandarización y consolidación de resultados de la **primera vuelta presidencial Colombia 2026** desde la API oficial de la Registraduría Nacional.

Desarrollado para **Esri Colombia** como parte de un pipeline electoral más amplio que incluye también los escrutinios del Congreso.

---

## Estructura del repositorio

```
primera vuelta/
│
├── explorar.py                        # Exploración inicial de la API
├── consultar.py                       # Inventario exhaustivo de campos disponibles
├── departamental.py                   # Extractor de resultados a nivel departamental
├── municipal.py                       # Extractor de resultados a nivel municipal
├── organizarD.py                      # Genera resumen_departamentos.csv
├── organizarM.py                      # Genera resumen_municipios.csv
├── verificar.py                       # Verifica granularidad y tipo de datos de la API
│
├── Maestro_Municipios_Colombia.csv    # Tabla de referencia con códigos Esri/DIVIPOLA
├── nomenclator_presidencial.json      # Estructura de territorios descargada de la API
├── muestra_presidencial.json          # Muestra del JSON de Bogotá (referencia de estructura)
├── inventario_campos.json             # Catálogo completo de campos de la API
├── inventario_campos.csv              # Mismo catálogo en formato tabla
├── inventario_campos.md               # Catálogo legible con hallazgos y conclusiones
├── verificar_granularidad.json        # Reporte de verificación de escrutinio y detalle
│
└── README.md
```

Los archivos CSV de resultados (`presidencial_departamentos.csv`, `presidencial_municipios.csv`, etc.) **no se incluyen en el repositorio** por su tamaño. Se generan corriendo los scripts según el orden indicado abajo.

---

## Dependencias

```
pip install requests pandas openpyxl tqdm
```

Con Python en ruta no estándar (Windows):

```
C:\Python313\python.exe -m pip install requests pandas openpyxl tqdm
```

---

## Orden de ejecución

### 1. explorar.py
Exploración inicial de la API. Prueba patrones de URL, lee el `config.json` y el `nomenclator.json`, descarga una muestra de departamentos y guarda un reporte JSON con los hallazgos. Fue el primer paso para descubrir cómo está estructurada la API y cuál es la URL correcta para los datos de votos.

**Genera:** `nomenclator_presidencial.json`, `muestra_presidencial.json`, `exploracion_presidencial_YYYYMMDD_HHMMSS.json`

```
python explorar.py
```

### 2. consultar.py
Inventario exhaustivo de todos los campos disponibles en la API. Descarga una muestra representativa de ~43 territorios (capitales, municipios rurales, consulados, nivel nacional) y cataloga cada campo JSON con su tipo, frecuencia y valores de ejemplo.

**Requiere:** `nomenclator_presidencial.json`  
**Genera:** `inventario_campos.json`, `inventario_campos.csv`, `inventario_campos.md`

```
python consultar.py
```

### 3. departamental.py
Descarga los resultados de todos los departamentos y el nivel nacional, estandariza los nombres y códigos cruzando con el Maestro de Municipios, e identifica el candidato ganador por territorio. Genera una fila por candidato por departamento, más tres filas adicionales para votos en blanco, nulos y no marcados.

**Requiere:** `nomenclator_presidencial.json`, `Maestro_Municipios_Colombia.csv`  
**Genera:** `presidencial_departamentos.csv`, `presidencial_departamentos.xlsx`

```
python departamental.py
```

### 4. municipal.py
Igual que el anterior pero a nivel municipal. Recorre los ~1122 municipios colombianos. Incluye barra de progreso. Tarda aproximadamente 7 minutos.

**Requiere:** `nomenclator_presidencial.json`, `Maestro_Municipios_Colombia.csv`  
**Genera:** `presidencial_municipios.csv`, `presidencial_municipios.xlsx`, `municipios_sin_datos.txt` (si aplica)

```
python municipal.py
```

### 5. organizarD.py
Lee `presidencial_departamentos.csv` y genera un resumen compacto con una fila por departamento: votos válidos, blancos, nulos, abstención y porcentajes, sin el desglose por candidato.

**Requiere:** `presidencial_departamentos.csv`  
**Genera:** `resumen_departamentos.csv`

```
python organizarD.py
```

### 6. organizarM.py
Igual que el anterior pero para municipios.

**Requiere:** `presidencial_municipios.csv`  
**Genera:** `resumen_municipios.csv`

```
python organizarM.py
```

### 7. verificar.py
Confirma que los datos son de escrutinio oficial (no preconteo), revisa el porcentaje de mesas escrutadas, y prueba si hay datos disponibles a nivel de puesto de votación.

**Genera:** `verificar_granularidad.json`

```
python verificar.py
```

---

## Archivos de referencia incluidos

### Maestro_Municipios_Colombia.csv
Tabla maestra con los 1122 municipios de Colombia. Es la clave de estandarización de todo el pipeline: permite traducir los nombres y códigos internos de la API de la Registraduría a la nomenclatura oficial de Esri Colombia.

| Columna | Descripción |
|---|---|
| `dpto_ccdgo` | Código departamento (2 dígitos, DIVIPOLA) |
| `mpio_ccdgo` | Código municipio (3 dígitos) |
| `mpio_cdpmp` | Código completo municipio (5 dígitos) — clave para join en ArcGIS |
| `departamento_esri` | Nombre departamento en nomenclatura Esri |
| `departamento_divipola` | Nombre departamento en nomenclatura DIVIPOLA |
| `departamento_registraduria` | Nombre como lo usa la Registraduría |
| `municipio_esri` | Nombre municipio en nomenclatura Esri |
| `municipio_oficial_divipola` | Nombre oficial DIVIPOLA |
| `municipio_divipola` | Nombre municipio DIVIPOLA |
| `municipio_registraduria` | Nombre municipio como lo usa la Registraduría |

### nomenclator_presidencial.json
Lista plana de todos los territorios con sus códigos internos de la API (`co`). Nivel 1 = nacional, nivel 2 = departamentos, nivel 3 = municipios. Los códigos `co` de la API no son iguales a los códigos DIVIPOLA — la traducción se hace dentro de los scripts usando el Maestro de Municipios.

### inventario_campos.md
Reporte del catálogo de campos disponibles en la API, generado por `consultar.py`. Documenta qué información se puede extraer de cada llamada: métricas de participación, composición del voto, datos por candidato, estado del escrutinio e historial de actualizaciones.

---

## Notas técnicas

**SSL:** La Registraduría usa un certificado autofirmado. Todos los scripts usan `verify=False` con supresión de warnings de urllib3.

**Códigos de la API vs DIVIPOLA:** La API usa una codificación propia que no coincide con DIVIPOLA. Por ejemplo, Antioquia es `01` en la API pero `05` en DIVIPOLA; Amazonas es `60` vs `91`. La traducción se hace con una tabla explícita dentro de cada script.

**Caso especial Vaupés:** Morichal/Papunagua tiene código `68010` en la API pero está registrado en el maestro como Papunahua con `mpio_cdpmp=97777` y sin nombre en `municipio_registraduria`. Está mapeado manualmente en los scripts.

**Entorno Windows con Python en ruta no estándar:** Reemplazar `python` por `C:\Python313\python.exe` en todos los comandos.

---

## API utilizada

```
Base URL:    https://resultados.registraduria.gov.co/json/ACT/PR/{codigo}.json
Nomenclator: https://resultados.registraduria.gov.co/json/web/nomenclator.json
```

Los datos corresponden al **escrutinio oficial** de primera vuelta (31 de mayo de 2026), no al preconteo. La granularidad disponible es a nivel municipal.
