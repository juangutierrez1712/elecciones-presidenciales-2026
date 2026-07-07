# Inventario de campos — API Presidencial 2026

**Generado:** 2026-06-04 16:26  
**Base URL:** `https://resultados.registraduria.gov.co/json/ACT/PR/{codigo}.json`  
**Territorios muestreados:** 13  
**Total campos encontrados:** 109  

---

## Territorios muestreados

| Descripción | Código | Datos |
|---|---|---|
| Bogotá D.C. | `16001` | ❌ sin datos |
| Medellín | `05001` | ✅ |
| Cali | `76001` | ❌ sin datos |
| Barranquilla | `08001` | ❌ sin datos |
| Cartagena | `13001` | ✅ |
| Bucaramanga | `68001` | ✅ |
| Cúcuta | `54001` | ✅ |
| Pereira | `66001` | ❌ sin datos |
| Manizales | `17001` | ✅ |
| Ibagué | `73001` | ❌ sin datos |
| Pasto | `52001` | ✅ |
| Montería | `23001` | ✅ |
| Armenia | `63001` | ❌ sin datos |
| Popayán | `19001` | ✅ |
| Valledupar | `20001` | ❌ sin datos |
| Neiva | `41001` | ❌ sin datos |
| Santa Marta | `47001` | ❌ sin datos |
| Villavicencio | `50001` | ✅ |
| Riohacha | `44001` | ✅ |
| Sincelejo | `70001` | ❌ sin datos |
| Florencia | `18001` | ❌ sin datos |
| Tunja | `15001` | ❌ sin datos |
| Yopal | `85001` | ❌ sin datos |
| Mocoa | `86001` | ❌ sin datos |
| Arauca | `81001` | ❌ sin datos |
| San José del Guaviare | `95001` | ❌ sin datos |
| Leticia | `91001` | ❌ sin datos |
| Puerto Inírida | `94001` | ❌ sin datos |
| Mitú | `97001` | ❌ sin datos |
| Puerto Carreño | `99001` | ❌ sin datos |
| Quibdó | `27001` | ✅ |
| El Encanto (Amazonas) | `91263` | ❌ sin datos |
| La Pedrera (Amazonas) | `91405` | ❌ sin datos |
| Morichal / Papunagua | `95200` | ❌ sin datos |
| Puerto Alegría (Amazonas) | `91530` | ❌ sin datos |
| Bello (Antioquia) | `05088` | ❌ sin datos |
| Soacha (Cundinamarca) | `25754` | ❌ sin datos |
| Soledad (Atlántico) | `08758` | ❌ sin datos |
| Itagüí (Antioquia) | `05360` | ❌ sin datos |
| Departamento Antioquia | `05000` | ❌ sin datos |
| Departamento Valle | `76000` | ❌ sin datos |
| Departamento Bogotá | `16000` | ❌ sin datos |
| Departamento Amazonas | `91000` | ❌ sin datos |
| Nacional | `00` | ✅ |
| Consulados (nivel) | `88000` | ❌ sin datos |
| Estados Unidos | `88360` | ✅ |
| Venezuela | `88780` | ❌ sin datos |
| España | `88724` | ❌ sin datos |
| Ecuador | `88218` | ❌ sin datos |
| México | `88484` | ❌ sin datos |

---

## Campos por sección

### `amb`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `amb` | str | 100.0% |  | 05001 · 13001 · 68001 · 54001 · 17001 |

### `camaras`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `camaras` | list[1] | 100.0% |  |  |
| `camaras.__len__` | int (longitud lista) | 100.0% | ✓ | 1 |
| `camaras[0].cam` | str | 100.0% | ✓ | 0 |
| `camaras[0].carg` | str | 100.0% | ✓ | 0 |
| `camaras[0].cargElectos` | str | 100.0% | ✓ | 0 |
| `camaras[0].cargEmpatados` | str | 100.0% | ✓ | 0 |
| `camaras[0].cargtota` | str | 100.0% | ✓ |  |
| `camaras[0].cir` | str | 100.0% |  | 0 · 1 |
| `camaras[0].mapagan` | list[0] | 100.0% |  |  |
| `camaras[0].mapagan.__len__` | int (longitud lista) | 100.0% |  | 0 · 34 |
| `camaras[0].mapagan[0].amb` | str | 7.7% | ✓ | 60 |
| `camaras[0].mapagan[0].cantotabla` | dict[6 keys] | 7.7% |  |  |
| `camaras[0].mapagan[0].cantotabla.apecan` | str | 7.7% | ✓ | CEPEDA CASTRO |
| `camaras[0].mapagan[0].cantotabla.apecan2` | str | 7.7% | ✓ | QUILCUE VIVAS |
| `camaras[0].mapagan[0].cantotabla.codcan` | str | 7.7% | ✓ | 1 |
| `camaras[0].mapagan[0].cantotabla.nomcan` | str | 7.7% | ✓ | IVÁN |
| `camaras[0].mapagan[0].cantotabla.nomcan2` | str | 7.7% | ✓ | AIDA MARINA |
| `camaras[0].mapagan[0].cantotabla.sorteo` | str | 7.7% | ✓ | 1 |
| `camaras[0].mapagan[0].carg` | str | 7.7% | ✓ | 0 |
| `camaras[0].mapagan[0].codpar` | str | 7.7% | ✓ | 7 |
| `camaras[0].mapagan[0].hayEmpate` | str | 7.7% | ✓ | 0 |
| `camaras[0].mapagan[0].mesesc` | str | 7.7% | ✓ | 176 |
| `camaras[0].mapagan[0].nombre` | str | 7.7% | ✓ | AMAZONAS |
| `camaras[0].mapagan[0].pmesesc` | str | 7.7% | ✓ | 100% |
| `camaras[0].mapagan[0].pvot` | str | 7.7% | ✓ | 55,31% |
| `camaras[0].mapagan[0].pvotant` | str | 7.7% | ✓ | 44,62% |
| `camaras[0].mapagan[0].vot` | str | 7.7% | ✓ | 13954 |
| `camaras[0].mapagan[0].votant` | str | 7.7% | ✓ | 25557 |
| `camaras[0].mapagan[0].votcan` | str | 7.7% | ✓ | 24748 |
| `camaras[0].partotabla` | list[13] | 100.0% |  |  |
| `camaras[0].partotabla.__len__` | int (longitud lista) | 100.0% | ✓ | 13 |
| `camaras[0].partotabla[0].act` | dict[8 keys] | 100.0% |  |  |
| `camaras[0].partotabla[0].act.cam` | str | 100.0% | ✓ | 0 |
| `camaras[0].partotabla[0].act.cantotabla` | list[1] | 100.0% |  |  |
| `camaras[0].partotabla[0].act.cantotabla.__len__` | int (longitud lista) | 100.0% | ✓ | 1 |
| `camaras[0].partotabla[0].act.cantotabla[0].amb` | str | 100.0% |  | 05001 · 13001 · 68001 · 54001 · 17001 |
| `camaras[0].partotabla[0].act.cantotabla[0].apecan` | str | 100.0% |  | CEPEDA CASTRO · DE LA ESPRIELLA |
| `camaras[0].partotabla[0].act.cantotabla[0].apecan2` | str | 100.0% |  | QUILCUE VIVAS · RESTREPO ABONDANO |
| `camaras[0].partotabla[0].act.cantotabla[0].carg` | str | 100.0% | ✓ | 0 |
| `camaras[0].partotabla[0].act.cantotabla[0].cedula` | str | 100.0% |  | 79262397 · 11004242 |
| `camaras[0].partotabla[0].act.cantotabla[0].codcan` | str | 100.0% |  | 1 · 4 |
| `camaras[0].partotabla[0].act.cantotabla[0].empate` | str | 100.0% | ✓ | 0 |
| `camaras[0].partotabla[0].act.cantotabla[0].nomcan` | str | 100.0% |  | IVÁN · ABELARDO |
| `camaras[0].partotabla[0].act.cantotabla[0].nomcan2` | str | 100.0% |  | AIDA MARINA · JOSÉ MANUEL |
| `camaras[0].partotabla[0].act.cantotabla[0].pref` | str | 100.0% | ✓ | 1 |
| `camaras[0].partotabla[0].act.cantotabla[0].pvot` | str | 100.0% |  | 57,28% · 50,47% · 74,24% · 47,64% · 74,49% |
| `camaras[0].partotabla[0].act.cantotabla[0].sorteo` | str | 100.0% |  | 1 · 5 |
| `camaras[0].partotabla[0].act.cantotabla[0].vot` | str | 100.0% |  | 239504 · 104497 · 5531 · 12040 · 29900 |
| `camaras[0].partotabla[0].act.carg` | str | 100.0% | ✓ | 0 |
| `camaras[0].partotabla[0].act.cargElectos` | str | 100.0% | ✓ | 0 |
| `camaras[0].partotabla[0].act.cargEmpatados` | str | 100.0% | ✓ | 0 |
| `camaras[0].partotabla[0].act.codpar` | str | 100.0% |  | 7 · 10 |
| `camaras[0].partotabla[0].act.pvot` | str | 100.0% |  | 57,28% · 50,47% · 74,24% · 47,64% · 74,49% |
| `camaras[0].partotabla[0].act.vot` | str | 100.0% |  | 239504 · 104497 · 5531 · 12040 · 29900 |
| `camaras[0].totales` | dict[1 keys] | 100.0% |  |  |
| `camaras[0].totales.act` | dict[13 keys] | 100.0% |  |  |
| `camaras[0].totales.act.pvotant` | str | 100.0% |  | 48,54% · 55,77% · 37,56% · 53,65% · 46,49% |
| `camaras[0].totales.act.pvotbla` | str | 100.0% |  | 1,89% · 1,48% · 1,62% · 3,30% · 1,96% |
| `camaras[0].totales.act.pvotcam` | str | 100.0% | ✓ | 0% |
| `camaras[0].totales.act.pvotcan` | str | 100.0% |  | 98,10% · 98,51% · 98,37% · 96,69% · 98,03% |
| `camaras[0].totales.act.pvotnma` | str | 100.0% |  | 0,12% · 0,15% · 0,30% · 0,39% · 0,36% |
| `camaras[0].totales.act.pvotnul` | str | 100.0% |  | 0,46% · 0,60% · 0,50% · 2,13% · 2,08% |
| `camaras[0].totales.act.pvotval` | str | 100.0% |  | 99,40% · 99,24% · 99,18% · 97,46% · 97,55% |
| `camaras[0].totales.act.votant` | str | 100.0% |  | 420599 · 208585 · 7511 · 25927 · 41145 |
| `camaras[0].totales.act.votbla` | str | 100.0% |  | 7905 · 3075 · 121 · 835 · 789 |
| `camaras[0].totales.act.votcan` | str | 100.0% |  | 410205 · 203933 · 7329 · 24436 · 39349 |
| `camaras[0].totales.act.votnma` | str | 100.0% |  | 545 · 314 · 23 · 102 · 150 |
| `camaras[0].totales.act.votnul` | str | 100.0% |  | 1944 · 1263 · 38 · 554 · 857 |
| `camaras[0].totales.act.votval` | str | 100.0% |  | 418110 · 207008 · 7450 · 25271 · 40138 |

### `dept`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `dept` | str | 100.0% |  | 05 · 13 · 68 · 54 · 17 |

### `elec`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `elec` | str | 100.0% | ✓ | 1 |

### `historico`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `historico` | list[23] | 100.0% |  |  |
| `historico.__len__` | int (longitud lista) | 100.0% |  | 23 · 16 · 13 · 14 · 24 |
| `historico[0].mdhm` | str | 100.0% |  | 05311756 · 05311726 · 05311711 · 05311725 · 05311755 |
| `historico[0].mesesc` | str | 100.0% |  | 2517 · 1089 · 63 · 149 · 269 |
| `historico[0].mesfalt` | str | 100.0% |  | 1 · 2 · 4 |
| `historico[0].numact` | str | 100.0% |  | 22 · 15 · 12 · 13 · 23 |
| `historico[0].numdep` | str | 100.0% |  | 23 · 16 · 12 · 14 · 20 |
| `historico[0].pvotant` | str | 100.0% | ✓ |  |

### `iscircus`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `iscircus` | str | 100.0% |  | 0 · 1 |

### `mdhm`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `mdhm` | str | 100.0% |  | 05311806 · 05311741 · 05311716 · 05311730 · 05311816 |

### `numact`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `numact` | str | 100.0% |  | 23 · 16 · 13 · 14 · 24 |

### `numdep`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `numdep` | str | 100.0% |  | 25 · 19 · 13 · 15 · 27 |

### `shc`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `shc` | str | 100.0% | ✓ | 0 |

### `tope`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `tope` | str | 100.0% |  | 1 · 2 |

### `totales`

| Campo | Tipo | Frec. % | Constante | Ejemplos |
|---|---|---|---|---|
| `totales` | dict[1 keys] | 100.0% |  |  |
| `totales.act` | dict[21 keys] | 100.0% |  |  |
| `totales.act.absten` | str | 100.0% |  | 445848 · 165419 · 12482 · 22398 · 47342 |
| `totales.act.carg` | str | 100.0% | ✓ | 0 |
| `totales.act.cargElectos` | str | 100.0% | ✓ | 0 |
| `totales.act.cargEmpatados` | str | 100.0% | ✓ | 0 |
| `totales.act.cargtota` | str | 100.0% | ✓ | 0 |
| `totales.act.centota` | str | 100.0% |  | 866447 · 374004 · 19993 · 48325 · 88487 |
| `totales.act.meserr` | str | 100.0% | ✓ | 0 |
| `totales.act.mesesc` | str | 100.0% |  | 2518 · 1090 · 64 · 150 · 271 |
| `totales.act.metota` | str | 100.0% |  | 2518 · 1090 · 64 · 150 · 271 |
| `totales.act.pabsten` | str | 100.0% |  | 51,45% · 44,22% · 62,43% · 46,34% · 53,50% |
| `totales.act.pmesesc` | str | 100.0% | ✓ | 100% |
| `totales.act.pvotant` | str | 100.0% |  | 48,54% · 55,77% · 37,56% · 53,65% · 46,49% |
| `totales.act.pvotblan` | str | 100.0% |  | 1,89% · 1,48% · 1,62% · 3,30% · 1,96% |
| `totales.act.pvotnma` | str | 100.0% |  | 0,12% · 0,15% · 0,30% · 0,39% · 0,36% |
| `totales.act.pvotnul` | str | 100.0% |  | 0,46% · 0,60% · 0,50% · 2,13% · 2,08% |
| `totales.act.pvotval` | str | 100.0% |  | 99,40% · 99,24% · 99,18% · 97,46% · 97,55% |
| `totales.act.votant` | str | 100.0% |  | 420599 · 208585 · 7511 · 25927 · 41145 |
| `totales.act.votblan` | str | 100.0% |  | 7905 · 3075 · 121 · 835 · 789 |
| `totales.act.votnma` | str | 100.0% |  | 545 · 314 · 23 · 102 · 150 |
| `totales.act.votnul` | str | 100.0% |  | 1944 · 1263 · 38 · 554 · 857 |
| `totales.act.votval` | str | 100.0% |  | 418110 · 207008 · 7450 · 25271 · 40138 |

---

## Resumen de hallazgos

- **Campos siempre presentes (≥90%):** 85
- **Campos opcionales (<90%):** 19
- **Campos con valor constante:** 40

### Campos siempre presentes
- `amb` — str — ejemplos: 05001, 13001, 68001, 54001, 17001
- `camaras` — list[1] — ejemplos: 
- `camaras[0].cam` — str — ejemplos: 0
- `camaras[0].carg` — str — ejemplos: 0
- `camaras[0].cargElectos` — str — ejemplos: 0
- `camaras[0].cargEmpatados` — str — ejemplos: 0
- `camaras[0].cargtota` — str — ejemplos: 
- `camaras[0].cir` — str — ejemplos: 0, 1
- `camaras[0].mapagan` — list[0] — ejemplos: 
- `camaras[0].partotabla` — list[13] — ejemplos: 
- `camaras[0].partotabla[0].act` — dict[8 keys] — ejemplos: 
- `camaras[0].partotabla[0].act.cam` — str — ejemplos: 0
- `camaras[0].partotabla[0].act.cantotabla` — list[1] — ejemplos: 
- `camaras[0].partotabla[0].act.cantotabla[0].amb` — str — ejemplos: 05001, 13001, 68001, 54001, 17001
- `camaras[0].partotabla[0].act.cantotabla[0].apecan` — str — ejemplos: CEPEDA CASTRO, DE LA ESPRIELLA
- `camaras[0].partotabla[0].act.cantotabla[0].apecan2` — str — ejemplos: QUILCUE VIVAS, RESTREPO ABONDANO
- `camaras[0].partotabla[0].act.cantotabla[0].carg` — str — ejemplos: 0
- `camaras[0].partotabla[0].act.cantotabla[0].cedula` — str — ejemplos: 79262397, 11004242
- `camaras[0].partotabla[0].act.cantotabla[0].codcan` — str — ejemplos: 1, 4
- `camaras[0].partotabla[0].act.cantotabla[0].empate` — str — ejemplos: 0
- `camaras[0].partotabla[0].act.cantotabla[0].nomcan` — str — ejemplos: IVÁN, ABELARDO
- `camaras[0].partotabla[0].act.cantotabla[0].nomcan2` — str — ejemplos: AIDA MARINA, JOSÉ MANUEL
- `camaras[0].partotabla[0].act.cantotabla[0].pref` — str — ejemplos: 1
- `camaras[0].partotabla[0].act.cantotabla[0].pvot` — str — ejemplos: 57,28%, 50,47%, 74,24%, 47,64%, 74,49%
- `camaras[0].partotabla[0].act.cantotabla[0].sorteo` — str — ejemplos: 1, 5
- `camaras[0].partotabla[0].act.cantotabla[0].vot` — str — ejemplos: 239504, 104497, 5531, 12040, 29900
- `camaras[0].partotabla[0].act.carg` — str — ejemplos: 0
- `camaras[0].partotabla[0].act.cargElectos` — str — ejemplos: 0
- `camaras[0].partotabla[0].act.cargEmpatados` — str — ejemplos: 0
- `camaras[0].partotabla[0].act.codpar` — str — ejemplos: 7, 10
- `camaras[0].partotabla[0].act.pvot` — str — ejemplos: 57,28%, 50,47%, 74,24%, 47,64%, 74,49%
- `camaras[0].partotabla[0].act.vot` — str — ejemplos: 239504, 104497, 5531, 12040, 29900
- `camaras[0].totales` — dict[1 keys] — ejemplos: 
- `camaras[0].totales.act` — dict[13 keys] — ejemplos: 
- `camaras[0].totales.act.pvotant` — str — ejemplos: 48,54%, 55,77%, 37,56%, 53,65%, 46,49%
- `camaras[0].totales.act.pvotbla` — str — ejemplos: 1,89%, 1,48%, 1,62%, 3,30%, 1,96%
- `camaras[0].totales.act.pvotcam` — str — ejemplos: 0%
- `camaras[0].totales.act.pvotcan` — str — ejemplos: 98,10%, 98,51%, 98,37%, 96,69%, 98,03%
- `camaras[0].totales.act.pvotnma` — str — ejemplos: 0,12%, 0,15%, 0,30%, 0,39%, 0,36%
- `camaras[0].totales.act.pvotnul` — str — ejemplos: 0,46%, 0,60%, 0,50%, 2,13%, 2,08%
- `camaras[0].totales.act.pvotval` — str — ejemplos: 99,40%, 99,24%, 99,18%, 97,46%, 97,55%
- `camaras[0].totales.act.votant` — str — ejemplos: 420599, 208585, 7511, 25927, 41145
- `camaras[0].totales.act.votbla` — str — ejemplos: 7905, 3075, 121, 835, 789
- `camaras[0].totales.act.votcan` — str — ejemplos: 410205, 203933, 7329, 24436, 39349
- `camaras[0].totales.act.votnma` — str — ejemplos: 545, 314, 23, 102, 150
- `camaras[0].totales.act.votnul` — str — ejemplos: 1944, 1263, 38, 554, 857
- `camaras[0].totales.act.votval` — str — ejemplos: 418110, 207008, 7450, 25271, 40138
- `dept` — str — ejemplos: 05, 13, 68, 54, 17
- `elec` — str — ejemplos: 1
- `historico` — list[23] — ejemplos: 
- `historico[0].mdhm` — str — ejemplos: 05311756, 05311726, 05311711, 05311725, 05311755
- `historico[0].mesesc` — str — ejemplos: 2517, 1089, 63, 149, 269
- `historico[0].mesfalt` — str — ejemplos: 1, 2, 4
- `historico[0].numact` — str — ejemplos: 22, 15, 12, 13, 23
- `historico[0].numdep` — str — ejemplos: 23, 16, 12, 14, 20
- `historico[0].pvotant` — str — ejemplos: 
- `iscircus` — str — ejemplos: 0, 1
- `mdhm` — str — ejemplos: 05311806, 05311741, 05311716, 05311730, 05311816
- `numact` — str — ejemplos: 23, 16, 13, 14, 24
- `numdep` — str — ejemplos: 25, 19, 13, 15, 27
- `shc` — str — ejemplos: 0
- `tope` — str — ejemplos: 1, 2
- `totales` — dict[1 keys] — ejemplos: 
- `totales.act` — dict[21 keys] — ejemplos: 
- `totales.act.absten` — str — ejemplos: 445848, 165419, 12482, 22398, 47342
- `totales.act.carg` — str — ejemplos: 0
- `totales.act.cargElectos` — str — ejemplos: 0
- `totales.act.cargEmpatados` — str — ejemplos: 0
- `totales.act.cargtota` — str — ejemplos: 0
- `totales.act.centota` — str — ejemplos: 866447, 374004, 19993, 48325, 88487
- `totales.act.meserr` — str — ejemplos: 0
- `totales.act.mesesc` — str — ejemplos: 2518, 1090, 64, 150, 271
- `totales.act.metota` — str — ejemplos: 2518, 1090, 64, 150, 271
- `totales.act.pabsten` — str — ejemplos: 51,45%, 44,22%, 62,43%, 46,34%, 53,50%
- `totales.act.pmesesc` — str — ejemplos: 100%
- `totales.act.pvotant` — str — ejemplos: 48,54%, 55,77%, 37,56%, 53,65%, 46,49%
- `totales.act.pvotblan` — str — ejemplos: 1,89%, 1,48%, 1,62%, 3,30%, 1,96%
- `totales.act.pvotnma` — str — ejemplos: 0,12%, 0,15%, 0,30%, 0,39%, 0,36%
- `totales.act.pvotnul` — str — ejemplos: 0,46%, 0,60%, 0,50%, 2,13%, 2,08%
- `totales.act.pvotval` — str — ejemplos: 99,40%, 99,24%, 99,18%, 97,46%, 97,55%
- `totales.act.votant` — str — ejemplos: 420599, 208585, 7511, 25927, 41145
- `totales.act.votblan` — str — ejemplos: 7905, 3075, 121, 835, 789
- `totales.act.votnma` — str — ejemplos: 545, 314, 23, 102, 150
- `totales.act.votnul` — str — ejemplos: 1944, 1263, 38, 554, 857
- `totales.act.votval` — str — ejemplos: 418110, 207008, 7450, 25271, 40138

### Campos opcionales (aparecen en algunos territorios)
- `camaras[0].mapagan[0].amb` — 7.7% — ejemplos: 60
- `camaras[0].mapagan[0].cantotabla` — 7.7% — ejemplos: 
- `camaras[0].mapagan[0].cantotabla.apecan` — 7.7% — ejemplos: CEPEDA CASTRO
- `camaras[0].mapagan[0].cantotabla.apecan2` — 7.7% — ejemplos: QUILCUE VIVAS
- `camaras[0].mapagan[0].cantotabla.codcan` — 7.7% — ejemplos: 1
- `camaras[0].mapagan[0].cantotabla.nomcan` — 7.7% — ejemplos: IVÁN
- `camaras[0].mapagan[0].cantotabla.nomcan2` — 7.7% — ejemplos: AIDA MARINA
- `camaras[0].mapagan[0].cantotabla.sorteo` — 7.7% — ejemplos: 1
- `camaras[0].mapagan[0].carg` — 7.7% — ejemplos: 0
- `camaras[0].mapagan[0].codpar` — 7.7% — ejemplos: 7
- `camaras[0].mapagan[0].hayEmpate` — 7.7% — ejemplos: 0
- `camaras[0].mapagan[0].mesesc` — 7.7% — ejemplos: 176
- `camaras[0].mapagan[0].nombre` — 7.7% — ejemplos: AMAZONAS
- `camaras[0].mapagan[0].pmesesc` — 7.7% — ejemplos: 100%
- `camaras[0].mapagan[0].pvot` — 7.7% — ejemplos: 55,31%
- `camaras[0].mapagan[0].pvotant` — 7.7% — ejemplos: 44,62%
- `camaras[0].mapagan[0].vot` — 7.7% — ejemplos: 13954
- `camaras[0].mapagan[0].votant` — 7.7% — ejemplos: 25557
- `camaras[0].mapagan[0].votcan` — 7.7% — ejemplos: 24748
