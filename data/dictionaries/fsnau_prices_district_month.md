# Diccionario — `data/interim/predictors/fsnau_prices_district_month.csv`

F4. Precios de mercado FSNAU/FEWS NET por distrito y mes (2016-01 → 2026-10). Ver ADR-0004, nota de implementación 2.

| Columna | Definición |
|---|---|
| `district`, `month` | Clave armonizada y mes del precio |
| `available_from` | Primer origen que puede usarlo (= `month` + 2) |
| `region` | admin1 de COD-AB (para la imputación B1) |
| `n_markets` | Mercados propios del distrito ese mes (0 = ninguno) |
| `imputed` | True si el distrito no tenía ningún mercado ese mes |
| `cereal_usd`, `rice_usd`, `water_usd`, `goat_usd`, `wage_usd` | Mediana de los mercados del distrito, en USD (conversión de FEWS NET): cereal local y arroz por kg, agua por 200 L, cabra por cabeza, jornal por día |
| `tot_wage_cereal`, `tot_goat_cereal` | kg de cereal local por jornal y por cabra (cociente en moneda local, sin tipo de cambio) |
| `imp_<variable>` | True si el valor es la mediana regional (B1) |

Advertencia: entre el 53 % y el 71 % de los valores de 2018–2023 son medianas regionales.
