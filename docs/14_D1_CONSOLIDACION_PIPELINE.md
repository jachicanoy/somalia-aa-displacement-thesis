# 14 — D1: consolidación y limpieza del pipeline (2026-12-08)

**Objetivos que sirve:** O1 (integración reproducible de datos) y O2 (sin leakage). **Fase:** desarrollo.
**Regla:** D1 no cambia ningún resultado; solo traslada el código a un paquete probado y deja evidencia de ello.

## 1. Qué se hizo y por qué

| Paso | Qué | Por qué |
|---|---|---|
| 1 | Paquete `src/somdisp` (8 módulos), comentado línea a línea | La lógica estaba repartida en scripts que se importaban entre sí (`_common`, `p1_build_panels`). Un paquete único evita duplicar la normalización de distritos, la regla R2 y las fechas de corte |
| 2 | `scripts/pipeline/d1_rebuild_and_verify.py` | Reconstruye exposición, panel, umbrales y ACLED con el paquete y los compara con los archivos congelados de octubre |
| 3 | 18 pruebas `pytest` en `tests/` | Fijan el comportamiento: si un cambio futuro altera la regla R2 o introduce leakage, la prueba falla |
| 4 | `data/MANIFEST.sha256` (86 archivos de `data/raw`) | Cualquier cambio silencioso en un dato original se detecta con `check_manifest()` |
| 5 | Diccionarios en `data/dictionaries/` | Definición operativa de cada columna (qué mide, de dónde viene, qué advertencias tiene) |
| 6 | Badhan y Dhahar | Coordenadas con fuente (Wikipedia/gazetteer de 1951; GeoNames 61404). Los padres no cambian |

## 2. Módulos de `src/somdisp`

| Módulo | Contenido |
|---|---|
| `config` | Rutas y lectura única de `config/config.yaml`; `period_of()` |
| `hashing` | SHA-256 y manifiesto de `data/raw` |
| `districts` | `norm()`, `key()`, crosswalk de grafías, regla de padres (Badhan, Dhahar) |
| `excel` | Lectura de hojas con cabecera desplazada |
| `outcome` | Carga PSMN (con verificación de hash), actividad de llegadas, exposición de detección, panel y umbrales de pico |
| `availability` | Información disponible en el origen: `last_usable_month`, `target_month`, `asof`, `assert_no_future` |
| `acled` | Eventos y víctimas por distrito y mes |

## 3. Resultado de la verificación

| Tabla | Resultado |
|---|---|
| `spike_thresholds.csv` | Idéntica byte a byte |
| `acled_district_month.csv` | Idéntica byte a byte |
| `origin_detection_exposure.csv` | Valores iguales; diferencias máximas de 3,3·10⁻¹⁶ (redondeo de coma flotante Windows/Linux en el producto matricial) |
| `outcome_panel.csv` | `y` y máscara de faltantes **idénticas**; `exposure_back3` con la misma diferencia de 10⁻¹⁶ |

Una prueba comprueba que ninguna celda tiene exposición a menos de 10⁻⁹ del umbral 0,8: el redondeo entre plataformas
no puede convertir un cero en faltante ni al revés.

## 4. Pruebas (`python -m pytest tests`)

- **Distritos:** grafías equivalentes → misma clave; idempotencia; sin cadenas en el crosswalk; padres válidos.
- **Disponibilidad:** L = 2 leído de la configuración; aritmética origen/horizonte; L = 0 prohibido; `asof` descarta
  meses no publicados; `assert_no_future` detecta leakage.
- **Regla R2 (sintética):** la ventana t−2..t no mira al futuro; pesos = reparto de salidas; datos de 2024+ no cambian
  los pesos.
- **Regresión y leakage (datos reales):** el panel reproduce el congelado; **la exposición de 2018–2023 es idéntica si se
  borran todos los registros posteriores a 2023**; los umbrales de pico no se mueven si se alteran los valores de prueba.
- **ACLED:** ceros explícitos, regla del padre, exclusión de otros países.

## 5. Pendientes que D1 deja identificados

- CHIRPS: el CHC movió la ruta a `/products/CHIRPS/v2.0/` (ya hay sep y oct-2026). Migrar el script a `somdisp` en D2.
- COD-AB: HDX publicó una actualización el 2026-12-08 (en disco: v03, descargada el 2026-10-05). Revisar si incluye
  Badhan y Dhahar antes de cambiar nada.
- Badhan está a 3,8 km del límite Ceerigaabo/Laasqoray: análisis de sensibilidad del padre.
- Los scripts antiguos de `scripts/analysis` y `scripts/predictors` se conservan como registro; los nuevos pasos deben
  importar `somdisp`.
- Entorno probado: Python 3.10 + pandas 2.3.3 (VM Linux); el de referencia es Python 3.11 (`environment.yml`).
