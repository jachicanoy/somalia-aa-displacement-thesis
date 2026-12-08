# 15 — Descargas manuales pendientes (2026-12-08)

Tres fuentes requieren tu cuenta o tu sesión. Regla común: **no sobrescribir ni borrar ningún archivo existente de
`data/raw`**; cada descarga nueva va en su propia carpeta o con la fecha en el nombre, y lleva un `ACCESS_DATE.txt`.
Cuando estén en su sitio, avísame: actualizo el manifiesto, verifico hashes y lo integro.

Base: `C:\ULoyola_PhD_Thesis\` (abajo, rutas relativas a esta carpeta).

---

## 1. PSMN de ACNUR (sep–nov 2026) — para V3

**Para qué:** la réplica prospectiva V3 empieza en 2026-09. La exportación congelada (2026-10-03) llega a 2026-08 y
**no se toca** (es la del ADR-0001 y de V2).

1. Abre el tablero PSMN Somalia: https://data.unhcr.org/fr/dataviz/440
2. Repite el procedimiento del 3-oct: descarga el libro Excel completo del conjunto de datos (el que contenía la hoja
   `GitHub_XLSX_Dataset_PRMN_202609`). No filtres nada en el tablero: necesito todo el histórico (permite medir
   revisiones frente a la exportación de octubre).
3. Guárdalo **sin renombrarlo** en una carpeta nueva:
   `data\raw\UNHCR_PRMN\powerbi_2026-12\`
4. Crea en esa carpeta `ACCESS_DATE.txt` con una línea: fecha y hora de descarga, URL del tablero y último mes que
   muestra el tablero.

Recomendación: repite la exportación **el día 1 de cada mes** en una carpeta `powerbi_AAAA-MM` (es la evidencia de qué
dato existía en cada origen de V3).

---

## 2. ACLED (nueva extracción) — antes de evaluar V2

**Para qué:** la extracción actual termina el 2026-04-24; V2 llega a 2026-08 y V3 sigue abierta.

1. Entra con tu cuenta en https://acleddata.com y abre la herramienta de exportación de datos (Data Export Tool /
   ACLED Explorer).
2. Filtros:
   - País: **Somalia** (o la misma región que en abril, *Eastern Africa*: el código filtra Somalia).
   - Fechas: **2015-01-01** hasta hoy.
   - Tipos de evento: **todos**.
   - Columnas: **todas**, incluida `timestamp` (fecha de última modificación: sirve para medir las revisiones).
3. Formato CSV. Guárdalo como:
   `data\raw\ACLED\ACLED Data_2026-12-DD.csv` (DD = día de descarga; mismo patrón que el archivo de abril).
4. No borres `ACLED Data_2026-04-28.csv`: comparar ambas versiones permite estimar cuánto se revisan los eventos.
5. Términos de ACLED: el CSV no se redistribuye ni se sube a git (ya está excluido).

---

## 3. ERA5-Land (humedad del suelo, temperatura) y NDVI MODIS — Google Earth Engine

**Para qué:** completar la enmienda 1 del ADR-0004 (vegetación, humedad del suelo, temperatura).

1. En el Code Editor de GEE (https://code.earthengine.google.com), pestaña *Assets* → *New* → *Shape files*: sube
   `outputs\gee\somdisp_districts_shp.zip` (74 polígonos COD-AB con el campo `district`). Nombre del asset:
   `somdisp_districts`.
2. Abre `scripts\gee\d2_era5land_modis_by_district.js`, pégalo en el editor y cambia la línea `ASSET` por la ruta de tu
   asset (`projects/<tu-proyecto>/assets/somdisp_districts`).
3. *Run* → pestaña *Tasks* → ejecuta las dos exportaciones (`somdisp_era5land_district_month` y
   `somdisp_modis_ndvi_district_month`). Van a la carpeta `somdisp_gee` de tu Google Drive.
4. Descarga los dos CSV y guárdalos sin renombrar en:
   `data\raw\GEE\` (crea la carpeta), con un `ACCESS_DATE.txt` que diga la fecha de ejecución y el ID de cada tarea.

**Dos advertencias para el diseño (las tendré en cuenta en D3):**
- ERA5-Land en GEE va unos **tres meses por detrás del tiempo real** → en el origen t entra hasta t−3 (más estricto que
  CHIRPS). Si se descargara desde Copernicus CDS el retraso sería de días, pero requiere tu clave de CDS en tu equipo.
- La media es la de los píxeles con centro dentro del distrito (misma regla que CHIRPS); con píxeles de 11 km, algún
  distrito pequeño puede quedar vacío en ERA5-Land (se tratará con su vecino o su padre, regla a documentar).
