# 12 — Marco de acción anticipatoria en Somalia y su relación con la tesis

**Fecha:** 2026-10-05 · **Fuentes:** documentos de FAO, WFP, SODMA y SWALIM aportados por J. A. Achicanoy (copia local
en `docs/referencias_aa/`, fuera de git).

> **Uso:** varios documentos son **borradores internos** (protocolos FAO, hoja de ruta). Sirven como contexto y para
> orientar el diseño. No se citan en la tesis ni en artículos sin autorización y sin verificar su versión publicada.
> Las cifras que contienen (muertes en exceso, desplazados, pérdidas) son secundarias y deben comprobarse con la
> fuente primaria antes de usarse (regla 2 de `CLAUDE.md`).

## 1. Documentos revisados

| Documento | Emisor | Fecha y estado | Contenido principal |
|---|---|---|---|
| Somalia National Anticipatory Actions Roadmap 2025–2028 | SoDMA (con WFP, FAO, ICPAC; consultora GALAYR) | Borrador, 2025 | Seis pilares: (1) triggers y umbrales armonizados multi-amenaza; (2) catálogo de acciones; (3) financiación; (4) comunicación; (5) investigación, innovación y aprendizaje, en colaboración con la academia; (6) coordinación y marco legal. El TWG nacional de AA lo copresiden SoDMA y los estados miembros. |
| National Drought AA Framework for Somalia | SoDMA y socios | Nov-2025 | Trigger en dos etapas. **Preparación:** pronóstico estacional, ~3 meses antes. **Activación:** ~1 mes antes; déficit de precipitación más indicadores en terreno en "High Risk Level". Indicadores: SPI-3, zVCI-3, humedad del suelo z-3, IPC ≥ 3, precios y enfermedades del ganado. Modelo de sequía en desarrollo (FutureWater–Galayr, financiado por WFP). Calendario: Gu, preparación dic–ene y activación en feb; Deyr, preparación jul–ago y activación en sep. |
| National Flood AA Framework Somalia | SoDMA / WFP | Sin fecha (≈2023–24) | **Preparación:** pronóstico semanal ICPAC WRF v4 con >90 % de probabilidad de lluvia intensa. **Activación:** pronóstico a 3 días de que los ríos Shabelle o Juba superen el "High Risk Level". Umbrales de río (moderado / alto / desborde): Doolow 4,5/5/6 m; Luuq 5,5/6/7; Bardheere 7,4/8,2/10,4; Bualle 9/10/12; Belet Weyne 6,5/7,3/8,3; Bulo Burti 6,5/7,2/8; Jowhar 5/5,25/5,5. Las series de caudal son demasiado escasas para un análisis estadístico robusto. |
| AA Protocol FAO Somalia (borradores de 08-may y 14/15-jun-2026) | FAO Somalia | Borrador; la versión de junio sustituye a la de mayo | Protocolo de sequía e inundación por medio de vida (secano, pastoral/agropastoral, ribereño, recesión de inundación, pesca). En junio se añade una referencia a los modelos de pronóstico de desplazamiento del DRC y el anexo de calibración de triggers. |
| 2024 La Niña Preparedness: Triggers for EW-EA | SoDMA, FAO (SWALIM/FSNAU), UNICEF | 6-oct-2024 | Trigger de sequía a partir del **tablero EW-EA de FSNAU**. Solo se seleccionan el CDI y el precio del agua (PoW). Alerta cuando el nº de indicadores en "Alarm" llega a 30; sequía plena cuando llega a 40–45. |
| AA Activation – April 2024 (inundaciones El Niño) | WFP / SoDMA | 2024 | Segunda activación del plan nacional (la primera fue en oct-2023). Trigger alcanzado el 19-abr-2024 en Baardheere, Luuq, Jowhar y Belet Weyne: alerta temprana a ~1,9 M de personas, efectivo a 79.512 personas (1,06 M USD), 14 botes preposicionados; 1,4 M USD en total. |

## 2. Elementos útiles para la tesis

### 2.1 El desplazamiento es un resultado explícito de la acción anticipatoria

- La **teoría del cambio del protocolo FAO (jun-2026)** reconoce el desplazamiento como "a primary, yet partly
  preventable, consequence of climate shocks and conflict". Incluye como resultado de corto plazo: *"households
  avoid forced displacement through pre-emptive livelihood protection and assisted mobility support"*.
- Propone además integrar **"DRC's displacement forecasting models"** y el **Learning Facility de SCALAA**, con
  Somalia como contexto de generación de evidencia.
- La hoja de ruta afirma que las acciones de FAO y SoDMA "averted displacement and/or migration from drought hotspots
  in rural areas to urban centres". Es una afirmación sin evidencia cuantitativa en el documento.

→ La variable del ADR-0001 (desplazamiento reportado **por distrito de origen**) está alineada con esta lógica:
mide lo que la AA pretende evitar, donde se origina. La tesis puede aportar la base de medición y predicción que
estos documentos dan por supuesta, **sin afirmar efectos causales de la AA**.

### 2.2 Fuente de predictores: el tablero EW-EA de FSNAU

Según el plan La Niña 2024, el tablero de FSNAU funciona desde **febrero de 2016** y sigue **22 indicadores
mensuales por distrito**:

| Grupo | Indicadores |
|---|---|
| Clima | CDI, lluvia, NDVI, precio del agua |
| Mercado | Precios de sorgo, maíz y arroz rojo; precio de la cabra; jornal; términos de intercambio cabra/cereal y jornal/cereal; coste de la cesta mínima |
| Nutrición | Nuevas admisiones por desnutrición aguda global |
| Salud | Casos de sarampión, casos y muertes por AWD/cólera, casos de malaria |
| Inseguridad | Incidentes y víctimas mortales |
| Desplazamiento | Llegadas y salidas (fuente probable: PRMN; **verificar**) |

Cada indicador se clasifica como Normal, Alerta o Alarma con umbrales definidos **por consenso de expertos**.

→ Es un conjunto casi ideal de predictores mensuales por distrito para 2016–2026. **Acción:** solicitar los datos
históricos con su fecha de publicación (versiones) a FSNAU. Hay que comprobar si las llegadas y salidas son del PRMN:
si lo son, no pueden usarse a la vez como predictor y como variable respuesta.

### 2.3 Triggers vigentes: una referencia operacional que se puede evaluar

- **Sequía (FAO, jun-2026).**
  - Preparación: ENSO ≥ 60 % de La Niña y ≥ 40 % de probabilidad de lluvia bajo lo normal.
  - Activación: ≥ 50 % bajo lo normal más un indicador temprano. Pueden ser lluvia < 60–70 % de la media en los
    primeros 10–20 días, CDI ≤ 0,6, estrés de vegetación, precios del agua o del forraje, o estrés de medios de
    vida confirmado por FSNAU.
  - Tramos del CDI: ≤ 0,6 activación; 0,6–0,8 alerta; ≥ 0,8 sin activación.
- **Inundación (FAO, jun-2026).**
  - Preparación: ENSO ≥ 60 % de El Niño y ≥ 40 % de probabilidad de lluvia sobre lo normal.
  - Activación ribereña (7–14 días antes): umbrales en Belet Weyne 6,50 m, Bulo Burte 6,50 m, Jowhar 5,00 m,
    Doolow 4,50 m, Luuq 5,50 m (y Deefow 6,50 m).
  - Inundación repentina (24–72 h antes): > 75 mm en 24 h (Somaliland); 75–85 mm/día (sur y centro).
- **Tiempos de anticipación.**
  - Sequía: preparación 3–6 meses antes; activación 1–3 meses antes del pico.
  - Inundación ribereña: 1 semana a 1 mes.
  - Inundación repentina: horas a 10 días.

**Lagunas metodológicas que la tesis puede cubrir:**

1. **La calibración no es una verificación.** El anexo de calibración del protocolo FAO solo revisa eventos
   positivos (sequías de 2016–17, 2020–23, Deyr 2024 y Deyr 2025/Jilaal 2026; inundaciones de Gu 2018, Deyr 2019,
   Deyr 2023 y Gu 2024). Responde "¿se habría activado?" sin calcular la tasa de falsas alarmas sobre la serie
   completa. Declara una confianza "media (50–75 %)".
2. **Umbrales ajustados a dos eventos.** El trigger La Niña de SWALIM elige indicadores y umbrales observando solo
   dos sequías (2016/17 y 2021/22). Es un ajuste dentro de la muestra, con riesgo alto de sobreajuste.

→ **Contribución posible** (capítulo o artículo): verificar formalmente estos triggers frente al desplazamiento
reportado por el PRMN/PSMN. Se medirían aciertos, falsas alarmas, eventos perdidos y distribución del tiempo de
anticipación, por distrito y temporada. Los triggers oficiales serían una **referencia operacional** frente a la
que comparar los modelos de la tesis. Se mide **capacidad predictiva**, no el impacto de la AA.

### 2.4 Implicaciones para el diseño (ADR pendientes)

- **Resolución temporal (ADR-0002).** El mes encaja con la sequía (1–3 meses de anticipación), pero es demasiado
  grueso para las inundaciones (días a semanas). Opciones: un análisis semanal secundario para inundaciones
  (el PRMN tiene clave semanal) o limitar las conclusiones sobre inundaciones al horizonte mensual.
- **Las activaciones de AA son un factor que se cruza con la serie.** Hubo activaciones en oct-2023 (FAO y WFP,
  inundaciones Deyr/El Niño), abr-2024 (WFP: Baardheere, Luuq, Jowhar, Belet Weyne) y oct-2024 (plan La Niña).
  Si la AA reduce el desplazamiento donde se activa, eso afecta al periodo de prueba 2024–2026. Hay que registrar
  fechas y distritos de cada activación como covariable o anotación, y discutirlo al interpretar.
- **Estacionalidad.** Jilaal (ene–mar), Gu (abr–jun), Hagaa/Xagaa (jul–sep), Deyr (oct–dic). Las variables y la
  validación deben respetar las ventanas de preparación y activación por temporada.
- **Predictores candidatos** citados por los marcos:
  - lluvia y probabilidades de pronóstico estacional ICPAC/SWALIM (versiones archivadas, para no usar información
    futura);
  - CDI de SWALIM, SPI-3, zVCI-3, humedad del suelo z-3;
  - niveles de los ríos Juba y Shabelle;
  - probabilidades ENSO de CPC/IRI;
  - IPC, precios FSNAU, precio del agua;
  - ACLED.

### 2.5 Encaje institucional

- El **Pilar 5 de la hoja de ruta** (investigación con la academia, revisiones posteriores a la acción, modelos
  de pronóstico con IA) y el **Pilar 1** (triggers armonizados e impact-based forecasting) son el espacio natural
  para la utilidad operacional de la tesis, vía el **TWG nacional de AA** presidido por SoDMA.
- La línea del **DRC** sobre pronóstico de desplazamiento y el **Learning Facility de SCALAA** son antecedentes y
  posibles colaboraciones. **Pendiente:** revisar su literatura y metodología.

## 3. Acciones derivadas

- [ ] Pedir a FSNAU el histórico del tablero EW-EA (22 indicadores × distrito × mes, desde feb-2016), con fechas de
      publicación y la fuente de las variables de desplazamiento.
- [ ] Pedir a SWALIM las series históricas de CDI y de los aforos de los ríos (y pronósticos archivados).
- [ ] Construir una tabla de activaciones de AA en Somalia (fecha, agencia, amenaza, distritos, cobertura) desde
      2023.
- [ ] Revisar la literatura del DRC sobre pronóstico de desplazamiento y la del SCALAA Learning Facility.
- [ ] Evaluar como posible artículo la verificación de los triggers oficiales frente al desplazamiento reportado.
- [ ] Añadir estas fuentes a `02_VERIFIED_SOURCES.md` (estado: borrador interno / pendiente de publicación).
