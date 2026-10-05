# 08 — Qué datos tenemos realmente (resumen no técnico)

**Fecha:** 2026-10-03 · Paso inicial del proyecto reiniciado

## Por qué hicimos esto

Antes de construir cualquier modelo, revisamos uno por uno los archivos de la carpeta de datos
originales. La pregunta es sencilla: **¿los datos permiten hacer lo que la propuesta de tesis promete?**
La revisión completa, con todos los pasos y cifras, está en `07_AUDITORIA_DATOS_RAW_TECNICO.md`.

## Qué hicimos

1. **Ordenamos la carpeta.** Dentro de los datos originales había también análisis, gráficos e
   informes de una etapa anterior. Los trasladamos (sin borrarlos) a una carpeta `legacy/` y no los
   usamos. La carpeta de datos originales contiene ahora solo lo que se descargó de las fuentes.
2. **Hicimos un inventario** de los 75 archivos y los agrupamos por *herramienta de recolección*, no
   por año. Esto importa porque la OIM ha usado varias herramientas distintas que miden cosas distintas.
3. **Leímos lo que la propia OIM dice** de cada herramienta (qué mide, dónde y con qué limitaciones).
4. **Revisamos las otras dos fuentes** (conflicto ACLED y lluvia CHIRPS) y si se pueden cruzar con los
   datos de desplazamiento.

## Lo principal que encontramos

- **No hay una serie larga y continua de desplazamiento.** La propuesta suponía datos mensuales por
  distrito desde 2015. En realidad hay piezas sueltas de seis herramientas diferentes. Algunas cuentan
  cuántos desplazados *hay* en un lugar; otras cuántos *llegan* cada semana; otras, cuántas personas
  pasan por puntos de tránsito. No se pueden unir como si fueran una sola serie.
- **La mejor fuente es reciente y parcial.** Desde octubre de 2023 la OIM registra cada semana las
  llegadas de desplazados y su causa principal (sequía, inundación o conflicto). Pero solo en ciudades y
  distritos elegidos según la crisis y la financiación disponible: a veces 25 distritos, a veces 5, y
  algunos meses ninguno. Solo cinco distritos (Baidoa, Dayniile, Kahda, Doolow y Diinsoor) tienen un
  registro casi continuo.
- **No sabemos cuándo hubo "cero" llegadas.** Los registros solo aparecen cuando llegó gente. Si un
  distrito no aparece una semana, no sabemos si no hubo llegadas o si nadie fue a preguntar.
- **El origen y la causa son aproximados.** Se registra el lugar de origen y la causa de *la mayoría*
  de quienes llegan, según informantes clave. No hay flujos completos de origen a destino.
- **Los datos de lluvia que había están mal preparados para predecir.** Los umbrales de "inundación" y
  "sequía" se calcularon con información de todos los años, incluidos los futuros. En un modelo de
  predicción eso hace trampa sin querer. Hay que recalcularlos desde la fuente original.
- **Los datos de conflicto se actualizan con retraso.** Muchos registros se modifican meses o años
  después del evento, así que hay que tener cuidado de no usar información que no se conocía en el
  momento de predecir.
- **Las fuentes no usan los mismos nombres de distritos.** Mogadiscio aparece dividido en 17
  subdistritos en unas fuentes y como uno solo en otras, y algunos nombres se escriben distinto
  (p. ej. Baidoa). Hace falta una tabla de equivalencias.
- **Faltan fuentes** que la propuesta menciona (seguridad alimentaria IPC, población, vegetación,
  mapas de inundación, mapas de distritos).

## Actualización: los datos de ACNUR (PRMN)

Descargamos y revisamos una segunda fuente de desplazamiento, la red de monitoreo de ACNUR (PRMN), que
es pública y de uso libre citando la fuente.

- **Es mucho más larga y completa:** registra cada mes, de enero de 2016 a agosto de 2023, cuántas
  personas se desplazaron, desde qué distrito, hacia cuál y por qué motivo (sequía, inundación, conflicto u
  otro). Unos 50–55 distritos tienen datos casi todos los meses desde 2018.
- **Tiene límites parecidos:** depende de una red de monitores, y en 2016–2017 la red era más pequeña, así
  que esos años no son del todo comparables con los siguientes. Tampoco registra los meses sin
  movimiento.
- **No coincide bien con los datos de la OIM.** En los cuatro distritos de Bay donde ambas fuentes se
  solapan (sep-2022 a may-2023), las cifras van en direcciones distintas: no miden lo mismo. Por eso no se
  pueden mezclar en una sola serie.
- Seis de cada diez personas registradas se movieron **dentro de su propio distrito**.

Con esta fuente, la tesis puede trabajar con un periodo largo (2016–2023) y muchos más distritos, algo que
el ETT de la OIM no permite.

## Qué significa para la tesis

La pregunta de investigación sigue siendo válida, pero **hay que ajustarla a los datos reales**. La
opción más realista es predecir **llegadas de desplazados a los principales centros de recepción**, en un
periodo corto (desde 2023) y con pocos distritos. El modelo tendría que ser sencillo y la validación,
honesta. También hay que estudiar **cómo la forma de recoger los datos afecta a lo que vemos**: esto
puede convertirse en un aporte propio de la tesis.

## Próximas decisiones (las toma Jerson)

1. Qué variable vamos a predecir: los datos de ACNUR (2016–2023), los de la OIM (2023–2026) o ambos como
   estudios separados.
2. Si Mogadiscio se trata como una sola unidad.
3. Qué datos se reservan para la prueba final; idealmente, semanas que todavía no se han publicado.
4. Qué fuentes adicionales descargar (mapas de distritos, lluvia original, seguridad alimentaria).
