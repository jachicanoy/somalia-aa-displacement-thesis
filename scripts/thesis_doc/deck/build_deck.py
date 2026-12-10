# Build the directors' deck (60 minutes) on the ULoyola template, with full speaker notes.
import copy, sys
sys.path.insert(0, "/home/claude/deck/build")
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE
from lib import *

SRC = "/home/claude/deck/s.pptx"
OUT = "/home/claude/deck/v2.pptx"
prs = Presentation(SRC)
L = {l.name: l for l in prs.slide_layouts}

# keep the slide-number placeholder XML of a content slide, then drop every slide except the cover
SLNUM = next(copy.deepcopy(sh._element) for sh in prs.slides[1].shapes if sh.name.startswith("Slide Number"))
sldIdLst = prs.slides._sldIdLst
for sldId in list(sldIdLst)[1:]:
    prs.part.drop_rel(sldId.rId); sldIdLst.remove(sldId)
cover = prs.slides[0]


def content(title):
    s = prs.slides.add_slide(L["CONTENT"])
    ph = next(p for p in s.placeholders if p.placeholder_format.idx == 101)
    tf = ph.text_frame; tf.text = ""
    r = tf.paragraphs[0].add_run(); r.text = title
    from lib import _font
    _font(r, 24, True, WHITE)
    s.shapes._spTree.append(copy.deepcopy(SLNUM))
    return s


def divider(num, title, sub):
    s = prs.slides.add_slide(L["DIVIDER"])
    from lib import _font
    for ph in s.placeholders:
        tf = ph.text_frame; tf.text = ""
        r = tf.paragraphs[0].add_run()
        if ph.placeholder_format.idx == 105:
            r.text = title; _font(r, 40, False, WHITE)
        else:
            r.text = sub; _font(r, 16, False, LMINT)
    text(s, 8.6, 2.2, 4.2, 2.9, [{"t": num, "bold": True, "color": MINT, "size": 170, "align": "r"}], anchor="m")
    return s


# =====================================================================================================  0. COVER
for sh in cover.shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("Avances de la fase"):
        sh.text_frame.paragraphs[0].runs[0].text = "Decisiones de diseño, limpieza de datos y pre-registro"
        for r in sh.text_frame.paragraphs[0].runs[1:]:
            r.text = ""
notes(cover, [
    "[0:00 – 1:00]",
    "Buenos días y gracias por el tiempo.",
    "En la reunión anterior no presenté resultados ni decisiones. Me pidieron dejar el diseño y concentrarme en el desarrollo, empezando por limpiar los datos. Hoy quiero hacer dos cosas: explicar desde el principio las decisiones de diseño que tomé en octubre, que ustedes todavía no conocen, y mostrar el trabajo de desarrollo de estas semanas.",
    "La presentación dura unos cincuenta y cinco minutos. Explico cada sigla y cada código la primera vez que aparece, y al final hay un glosario. Si algo no queda claro, interrúmpanme en cualquier momento.",
])

# =====================================================================================================  1. PURPOSE
s = content("Para qué es esta reunión")
cards = [
    ("1 · Explicar", "Las cuatro decisiones de diseño que tomé en octubre de 2026 y que no les había presentado: qué se predice, cómo se trata la falta de registros, cómo se evalúa y con qué modelos."),
    ("2 · Mostrar", "El trabajo de desarrollo que pidieron: código consolidado y probado, datos limpios y actualizados, la tabla de predictores sin fuga de información y el protocolo de evaluación escrito por adelantado."),
    ("3 · Pedir", "Su visto bueno a las cuatro decisiones y al protocolo, para congelarlo antes de ajustar ningún modelo; y su orientación sobre la revista del primer artículo y dos congresos."),
]
for i, (h, b) in enumerate(cards):
    x = 0.89 + i * 3.93
    rect(s, x, 1.5, 3.69, 3.95, fill=WHITE, radius=0.03)
    rect(s, x, 1.5, 3.69, 0.55, fill=[NAVY, TEAL, ORANGE][i], line=None, radius=0.1)
    text(s, x + 0.25, 1.5, 3.3, 0.55, [{"t": h, "bold": True, "color": WHITE, "size": 15}], anchor="m")
    text(s, x + 0.25, 2.3, 3.25, 3.0, [{"t": b, "size": 13, "color": DARK}], line=1.1)
callout(s, 5.75, "Todavía no hay resultados de modelos, y es deliberado: primero se fija cómo se va a evaluar y después se mira.")
notes(s, [
    "[1:00 – 2:30]",
    "Esta reunión tiene tres propósitos.",
    "El primero es explicar. En octubre tomé cuatro decisiones de diseño, que en el proyecto llamo registros de decisión. Definen qué se predice, qué hacer cuando no hay registros, cómo se evalúa y con qué modelos. No se las había presentado, así que les dedico la parte más larga de la reunión.",
    "El segundo es mostrar lo que pidieron: el trabajo de desarrollo. El código está consolidado y probado, los datos están limpios y actualizados, la tabla de predictores está construida sin usar información del futuro y el protocolo de evaluación está escrito antes de ver resultados.",
    "El tercero es pedir. Necesito su visto bueno a las cuatro decisiones y al protocolo, porque mi intención es congelar el protocolo antes de ajustar cualquier modelo. Y necesito su orientación sobre la revista para el primer artículo y sobre dos congresos, que son requisitos del programa.",
    "Quiero ser claro desde el principio: hoy no hay resultados de modelos. No es un retraso, es parte del método. Primero se fija cómo se va a evaluar, y solo después se mira si los predictores funcionan.",
])

# =====================================================================================================  2. AGENDA
s = content("Agenda")
rows = [("00", "Contexto y pregunta", "Qué pregunta la tesis y tres conceptos clave", "6 min"),
        ("01", "Las cuatro decisiones de diseño", "Qué se predice, ceros, evaluación y modelos", "18 min"),
        ("02", "Estado del arte", "Trabajos cercanos y aporte de la tesis", "3 min"),
        ("03", "Datos y limpieza", "Código, fuentes y problemas encontrados", "8 min"),
        ("04", "Tabla de predictores", "Cómo se evita usar información del futuro", "4 min"),
        ("05", "Pre-registro", "El protocolo de evaluación fijado por adelantado", "9 min"),
        ("06", "Decisiones y próximos pasos", "Lo que les pido hoy y lo que sigue", "4 min")]
for i, (n, a, b, m) in enumerate(rows):
    y = 1.45 + i * 0.7
    rect(s, 0.89, y, 11.55, 0.6, fill=WHITE if i % 2 else PALE, radius=0.08)
    text(s, 1.1, y, 0.8, 0.6, [{"t": n, "bold": True, "color": MINT, "size": 20}], anchor="m")
    text(s, 2.0, y, 4.1, 0.6, [{"t": a, "bold": True, "color": NAVY, "size": 15}], anchor="m")
    text(s, 6.2, y, 4.9, 0.6, [{"t": b, "color": GRAY, "size": 13}], anchor="m")
    text(s, 11.2, y, 1.05, 0.6, [{"t": m, "bold": True, "color": TEAL, "size": 13, "align": "r"}], anchor="m")
callout(s, 6.4, "Unos 55 minutos de exposición y tiempo para preguntas al final; pueden interrumpirme en cualquier momento.", size=12)
notes(s, [
    "[2:30 – 3:30]",
    "La presentación tiene siete bloques.",
    "Empiezo con la pregunta de la tesis y tres conceptos que uso todo el tiempo. Después viene el bloque más largo, unos dieciocho minutos: las cuatro decisiones de diseño, una por una.",
    "Luego repaso brevemente el estado del arte, porque en 2025 y 2026 apareció trabajo muy cercano. Después, el trabajo de desarrollo: cómo consolidé el código, qué fuentes uso y qué problemas encontré al limpiarlas; cómo construí la tabla de predictores sin usar información del futuro; y qué fija el protocolo de evaluación.",
    "Termino con las decisiones que les pido y los próximos pasos.",
])

# =====================================================================================================  00
d = divider("00", "Contexto y pregunta", "Qué se quiere saber y tres conceptos que uso en toda la presentación")
notes(d, ["[3:30]", "Empiezo por el contexto."])

s = content("La pregunta de la tesis")
rect(s, 0.89, 1.45, 11.55, 1.5, fill=NAVY, line=None, radius=0.06)
text(s, 1.2, 1.45, 10.9, 1.5, [{"t": "¿La información sobre clima, conflicto y vulnerabilidad que está publicada al inicio de cada mes permite anticipar cuántas personas se desplazarán desde cada distrito de Somalia el mes siguiente, mejor que la propia historia del desplazamiento?",
                                 "color": WHITE, "size": 16, "bold": True}], anchor="m", line=1.1)
y0 = card(s, 0.89, 3.2, 5.64, 3.15, head="Por qué Somalia")
dot_items(s, 1.14, y0, 5.2, [
    ("Datos:", "una serie mensual de desplazamiento por distrito, sin huecos, desde enero de 2016.", 0.55),
    ("Amenazas:", "sequía, inundación y conflicto, a menudo a la vez.", 0.55),
    ("Uso:", "existen marcos oficiales de acción anticipatoria (actuar antes del impacto) con disparadores definidos.", 0.8)], size=12)
y0 = card(s, 6.8, 3.2, 5.64, 3.15, head="Qué es y qué no es")
dot_items(s, 7.05, y0, 5.2, [
    ("Es predicción:", "¿se puede anticipar, con lo que se sabe en ese momento?", 0.55),
    ("No es causalidad:", "una variable puede ayudar a predecir sin ser la causa.", 0.55),
    ("Un resultado nulo es válido:", "si los predictores no mejoran a la historia, también es conocimiento útil.", 0.8)], size=12)
notes(s, [
    "[3:30 – 5:30]",
    "Esta es la pregunta de la tesis, en una frase. Quiero saber si lo que se sabe al inicio de cada mes sobre clima, conflicto y vulnerabilidad permite anticipar cuántas personas se desplazarán desde cada distrito de Somalia el mes siguiente. Y quiero saberlo comparado con algo concreto: lo que ya se podría predecir solo con la historia del desplazamiento.",
    "¿Por qué Somalia? Por tres razones. Primera: hay una serie mensual de desplazamiento por distrito, sin huecos, desde enero de 2016, que es muy poco común. Segunda: el país vive sequías, inundaciones y conflicto, a menudo al mismo tiempo. Tercera: existen marcos oficiales de acción anticipatoria, es decir, protocolos para actuar antes de que llegue el impacto, con disparadores definidos. Eso permite conectar la predicción con una decisión real.",
    "A la derecha, tres aclaraciones que guían todo el diseño. La tesis trata de predicción, no de causalidad: una variable puede ayudar a anticipar el desplazamiento sin ser su causa, y nunca voy a usar lenguaje causal. Y un resultado negativo es un resultado válido: si los predictores no mejoran a la historia, eso también es conocimiento útil para quien diseña sistemas de alerta temprana.",
])

s = content("Tres conceptos que uso en toda la presentación")
concepts = [
    ("Predicción fuera de muestra", "El modelo se evalúa en meses que no usó para aprender, y solo con la información que existía en el momento de predecir.",
     "Un modelo que se ajusta bien a los datos con los que aprendió no necesariamente predice bien el futuro."),
    ("Fuga de información", "Usar, sin darse cuenta, un dato que todavía no estaba publicado cuando se habría hecho la predicción.",
     "Ejemplo: usar la lluvia de octubre, publicada a mediados de noviembre, para predecir el 1 de noviembre. El modelo parece mejor de lo que sería en la realidad."),
    ("Referencia", "Un método simple que cualquiera podría usar, por ejemplo repetir el último valor observado o la media del distrito.",
     "Un modelo solo es útil si mejora a una referencia razonable; un buen número aislado no demuestra nada."),
]
for i, (h, a, b) in enumerate(concepts):
    x = 0.89 + i * 3.93
    y0 = card(s, x, 1.45, 3.69, 4.75, head=h)
    text(s, x + 0.22, y0, 3.25, 1.6, [{"t": a, "size": 13, "color": DARK, "bold": True}], line=1.05)
    rect(s, x + 0.22, y0 + 1.75, 3.25, 0.02, fill=LINE, line=None, shape=MSO_SHAPE.RECTANGLE)
    text(s, x + 0.22, y0 + 1.9, 3.25, 2.1, [{"t": b, "size": 12, "color": GRAY}], line=1.05)
callout(s, 6.3, "Todo el diseño busca que la evaluación reproduzca lo que habría pasado si el modelo se hubiera usado en tiempo real.", size=12)
notes(s, [
    "[5:30 – 7:30]",
    "Antes de entrar en las decisiones, tres conceptos que voy a usar todo el tiempo.",
    "El primero es la predicción fuera de muestra. Un modelo se evalúa en meses que no usó para aprender y solo con la información que existía en el momento de predecir. Es la diferencia entre ajustar bien el pasado y predecir el futuro.",
    "El segundo es la fuga de información, que en inglés se llama leakage. Consiste en usar, sin darse cuenta, un dato que todavía no estaba publicado. Por ejemplo, la lluvia de octubre se publica hacia mediados de noviembre. Si la uso para predecir el 1 de noviembre, el modelo parece mejor de lo que sería en la realidad. Gran parte del trabajo de desarrollo consistió en evitar esto.",
    "El tercero es la referencia. Es un método simple que cualquiera podría aplicar, como repetir el último dato conocido o usar la media del distrito. Un modelo solo tiene valor si mejora a una referencia razonable. Por eso, en lugar de reportar un número aislado, siempre voy a hablar de mejora frente a una referencia.",
])

s = content("Cómo está organizado el trabajo")
docs = [("Registro de decisión", "Documento corto por cada decisión metodológica: contexto, opciones consideradas, decisión y consecuencias. En inglés, ADR (Architecture Decision Record). Hay cuatro."),
        ("Pre-registro", "Protocolo que fija hipótesis, modelos, métricas e interpretación antes de ver resultados. Se congela con fecha."),
        ("Repositorio con historial", "Todo el código y los documentos, con cada cambio fechado. Los datos no se suben; se registra su huella digital.")]
for i, (h, b) in enumerate(docs):
    x = 0.89 + i * 3.93
    rect(s, x, 1.45, 3.69, 1.95, fill=WHITE, radius=0.04)
    text(s, x + 0.22, 1.55, 3.25, 0.4, [{"t": h, "bold": True, "color": NAVY, "size": 14}])
    text(s, x + 0.22, 1.98, 3.25, 1.35, [{"t": b, "size": 11.5, "color": DARK}], line=1.0)
text(s, 0.89, 3.6, 11.55, 0.35, [{"t": "HOJA DE RUTA DEL DESARROLLO", "bold": True, "color": TEAL, "size": 12}])
steps = [("D1", "Consolidar el código", "Hecho"), ("D2", "Actualizar y limpiar predictores", "Hecho"),
         ("D3", "Construir la tabla de predictores", "Hecho"), ("D4", "Escribir el pre-registro", "Hecho"),
         ("D5", "Ajustar los modelos y elegir uno", "Tras su visto bueno"), ("D6", "Evaluación confirmatoria", "Después de D5")]
for i, (c, t, st) in enumerate(steps):
    x = 0.89 + i * 1.95
    done = st == "Hecho"
    rect(s, x, 4.0, 1.8, 2.05, fill=NAVY if done else WHITE, line=None if done else LINE, radius=0.05)
    text(s, x + 0.15, 4.1, 1.5, 0.5, [{"t": c, "bold": True, "color": MINT if done else ORANGE, "size": 22}])
    text(s, x + 0.15, 4.65, 1.55, 0.85, [{"t": t, "bold": True, "color": WHITE if done else NAVY, "size": 12}], line=1.0)
    text(s, x + 0.15, 5.6, 1.55, 0.35, [{"t": st, "color": LMINT if done else ORANGE, "size": 11, "bold": True}])
callout(s, 6.2, "D1 a D4 se hicieron el 8 y 9 de diciembre de 2026. Ningún predictor se ha relacionado todavía con el desplazamiento.", size=12)
notes(s, [
    "[7:30 – 9:30]",
    "Así organizo el trabajo, para que todo sea verificable.",
    "Cada decisión metodológica queda en un registro de decisión: un documento corto con el contexto, las opciones que consideré, la decisión y sus consecuencias. En inglés se llaman ADR, de Architecture Decision Record; es una práctica de ingeniería de software que adapté a la tesis. Hay cuatro, y son el siguiente bloque.",
    "El pre-registro es el protocolo de evaluación escrito antes de ver resultados. Cuando ustedes den el visto bueno, lo congelo con una fecha y cualquier cambio posterior queda registrado como desviación.",
    "Y todo vive en un repositorio con historial: cada cambio tiene fecha y descripción. Los datos no se suben, pero cada archivo original tiene una huella digital que permite detectar cualquier modificación.",
    "Abajo está la hoja de ruta del desarrollo, en seis pasos. Los cuatro primeros los terminé el 8 y el 9 de diciembre: consolidar el código, actualizar los predictores, construir la tabla de predictores y escribir el pre-registro. El quinto, ajustar los modelos, empieza después de su visto bueno. El sexto es la evaluación final. Insisto en la frase de abajo: todavía no he relacionado ningún predictor con el desplazamiento.",
])

# =====================================================================================================  01 ADRs
d = divider("01", "Las cuatro decisiones de diseño", "Registros de decisión ADR-0001 a ADR-0004, de octubre de 2026, pendientes de su visto bueno")
notes(d, ["[9:30]", "Paso al bloque central: las cuatro decisiones de diseño. Las tomé en octubre de 2026, antes de construir ningún predictor, y siguen pendientes de su visto bueno."])

s = content("Las cuatro decisiones en una página")
table(s, 0.89, 1.45, [1.55, 3.0, 4.0, 3.0], [
    ["Decisión", "Pregunta que responde", "Qué se decidió", "Por qué"],
    ["ADR-0001", "¿Qué se predice?", "Personas desplazadas que reporta la red de monitoreo de ACNUR, por distrito de origen y mes", "Serie larga, sin huecos y más completa por origen; útil para actuar donde empieza el desplazamiento"],
    ["ADR-0002", "¿Cuándo un mes sin registros es cero? ¿Qué distritos?", "Cero solo si la red podía detectarlo; 52 distritos con buena detección; resolución mensual", "La red no registra ceros: evita confundir «sin monitoreo» con «sin desplazamiento»"],
    ["ADR-0003", "¿Desde cuándo, a qué plazo, contra qué y con qué métrica?", "Predicción el día 1 de cada mes para el mes siguiente; tres periodos de evaluación; cuatro referencias; dos métricas en orden", "Reproduce lo que se sabría en tiempo real y deja una sola prueba principal"],
    ["ADR-0004", "¿Con qué información y con qué modelos?", "Cuatro familias de predictores con fecha de publicación; tres modelos de complejidad creciente", "La complejidad debe ser proporcional a unas 3.700 observaciones dependientes"],
], size=11.5, row_h=1.0)
callout(s, 5.95, "Cada decisión se tomó antes de mirar la relación entre predictores y desplazamiento.", size=12)
siglas(s, "ADR, registro de decisión (Architecture Decision Record); ACNUR, Alto Comisionado de las Naciones Unidas para los Refugiados.")
notes(s, [
    "[9:30 – 11:00]",
    "Esta tabla resume las cuatro decisiones. Después las veo una por una.",
    "La primera decide qué se predice: el número de personas desplazadas que registra la red de monitoreo de ACNUR, el Alto Comisionado de las Naciones Unidas para los Refugiados, contado por el distrito del que salen y por mes.",
    "La segunda resuelve un problema práctico: la red no registra ceros. Cuando un distrito no tiene registros en un mes, hay que decidir si es cero o si simplemente nadie estaba mirando. También fija qué distritos entran en el análisis.",
    "La tercera define la tarea predictiva: desde qué día se predice, a qué plazo, contra qué referencias y con qué métricas.",
    "La cuarta decide con qué información y con qué modelos.",
    "Lo común a las cuatro es que se tomaron antes de mirar si los predictores se relacionan con el desplazamiento. Así ninguna decisión puede estar sesgada por los resultados.",
])

# ---------------- ADR-0001 (1/2)
s = content("ADR-0001 · Qué se predice")
y0 = card(s, 0.89, 1.45, 5.0, 4.85, head="La variable respuesta")
text(s, 1.12, y0, 4.55, 4.1, [
    {"t": "Número de personas que la red de monitoreo de ACNUR registra como desplazadas desde el distrito d durante el mes m.", "bold": True, "color": NAVY, "size": 13, "after": 10},
    {"t": "Suma de todos los motivos (sequía, inundación, conflicto, otros) y de todos los distritos de llegada.", "bullet": True, "size": 12},
    {"t": "Fuente: PRMN, hoy PSMN, de ACNUR. Panel de Power BI, enero de 2016 a agosto de 2026 en la versión congelada.", "bullet": True, "size": 12},
    {"t": "Se nombra «desplazamiento reportado por la red», no desplazamiento total: solo cuenta a quienes llegan a puntos monitoreados.", "bullet": True, "size": 12},
], line=1.05)
table(s, 6.1, 1.45, [2.6, 1.65, 2.09], [
    ["Opción considerada", "Problema", "Decisión"],
    ["Matriz de seguimiento de OIM (ETT)", "Serie corta (2023–2026), pocos distritos, sin ceros", "Estudio aparte"],
    ["Misma red, versión pública de HDX", "Termina en agosto de 2023", "Solo para medir revisiones"],
    ["Misma red, por distrito de llegada", "Panel menos completo", "Exploratoria"],
    [[("Misma red, por distrito de origen", {"bold": True, "color": TEAL})], "Solo cuenta a quienes llegan a la red", [("Elegida", {"bold": True, "color": TEAL})]],
    ["Unir OIM y ACNUR en una serie", "No miden lo mismo (correlación 0,12)", "Descartada"],
], size=10.5, row_h=0.7)
siglas(s, "PRMN, Protection and Return Monitoring Network; PSMN, Protection and Solutions Monitoring Network (red de monitoreo de protección y soluciones); OIM, Organización Internacional para las Migraciones; ETT, Emergency Trend Tracking (seguimiento de tendencias de emergencia); HDX, Humanitarian Data Exchange de OCHA (Oficina de Coordinación de Asuntos Humanitarios).")
notes(s, [
    "[11:00 – 12:30]",
    "La primera decisión es qué se predice, y de ella depende todo lo demás.",
    "La variable es el número de personas que la red de monitoreo de ACNUR registra como desplazadas desde un distrito en un mes, sumando todos los motivos y todos los destinos. La red se llamaba PRMN, Protection and Return Monitoring Network, y hoy se llama PSMN, Protection and Solutions Monitoring Network. Uso la exportación de su panel público, de enero de 2016 a agosto de 2026, en una versión congelada el 3 de octubre.",
    "Hay una precisión importante: la red solo cuenta a las personas que llegan a puntos monitoreados. Por eso hablo siempre de desplazamiento reportado por la red, no de desplazamiento total.",
    "A la derecha están las opciones que descarté. La alternativa natural era la matriz de seguimiento del desplazamiento de la OIM, la Organización Internacional para las Migraciones, en concreto su seguimiento de tendencias de emergencia, ETT. Pero empieza en 2023, cubre pocos distritos y no registra ceros, así que la dejo como estudio aparte. La versión pública de la red de ACNUR en HDX, la plataforma de datos de OCHA, termina en 2023 y solo la uso para medir revisiones.",
    "Elegí contar por distrito de origen y no de llegada porque el panel es mucho más completo, como verán en la siguiente diapositiva, y porque para la acción anticipatoria interesa saber dónde empieza el desplazamiento.",
    "Y descarté unir las dos fuentes en una sola serie: donde se solapan, su correlación es de apenas 0,12. Miden cosas distintas.",
])

# ---------------- ADR-0001 (2/2)
s = content("ADR-0001 · Cómo es la variable")
stats = [("88,5 %", "de las celdas distrito-mes con registro por origen en 2018–2023 (66,9 % por llegada)"),
         ("75,5 %", "con registro por origen en 2024–2026: la red se redujo"),
         ("200", "personas: mediana por distrito y mes con registro (2018–2023)"),
         ("≈ 30.000", "personas: percentil 99; el máximo ronda las 257.000")]
for i, (v, l) in enumerate(stats):
    x = 0.89 + i * 2.93
    rect(s, x, 1.45, 2.75, 2.35, fill=WHITE, radius=0.04)
    text(s, x + 0.18, 1.6, 2.4, 0.8, [{"t": v, "bold": True, "color": TEAL, "size": 30}], anchor="m")
    text(s, x + 0.18, 2.45, 2.4, 1.3, [{"t": l, "size": 11.5, "color": DARK}], line=1.0)
y0 = card(s, 0.89, 4.0, 11.55, 2.3, head="Consecuencias para el diseño")
dot_items(s, 1.14, y0, 11.1, [
    ("Muy asimétrica:", "pocos meses concentran casi todo el desplazamiento; se modela en escala logarítmica y se evalúan los picos aparte.", 0.42),
    ("Revisiones:", "frente a la versión pública, 2016 baja un 26 % y desde 2017 las diferencias son de 2 % o menos; 2016–2017 queda solo para sensibilidad.", 0.42),
    ("Cambio de cobertura:", "desde 2024 hay menos puntos de monitoreo; los resultados de ese periodo mezclan predicción y observación.", 0.42)], size=11.5, gap=0.06)
notes(s, [
    "[12:30 – 14:00]",
    "Cuatro cifras describen la variable.",
    "Por distrito de origen, el 88,5 % de las combinaciones de distrito y mes tienen registro en 2018 a 2023. Por distrito de llegada solo el 66,9 %. Esa es la razón principal para contar por origen.",
    "En 2024 a 2026 la cobertura baja al 75,5 %, porque la red tiene menos puntos de monitoreo. Esto importa mucho para la evaluación, como veremos.",
    "La variable es muy asimétrica: la mediana es de 200 personas por distrito y mes, pero el percentil 99 está en unas 30.000 y el máximo ronda las 257.000. Por eso se modela en escala logarítmica y los picos se evalúan por separado.",
    "Abajo están las consecuencias. La serie se revisa a posteriori: frente a la versión pública, 2016 baja un 26 %, pero desde 2017 las diferencias son de dos por ciento o menos. Por eso 2016 y 2017 quedan solo para análisis de sensibilidad. Y desde 2024 hay menos puntos de monitoreo, así que los resultados de ese periodo mezclan la capacidad de predecir con el cambio en la observación. Lo reportaré siempre separando ambas cosas.",
])

# ---------------- ADR-0002 (1/2)
s = content("ADR-0002 · El problema: la red no registra ceros")
# flow diagram: origin -> arrival point -> record
boxes = [("Distrito de origen", "Las personas salen", NAVY), ("Distrito de llegada", "¿Hay un punto de monitoreo activo?", TEAL), ("Registro", "Solo si la respuesta es sí", GREEN)]
for i, (h, b, c) in enumerate(boxes):
    x = 0.89 + i * 4.0
    rect(s, x, 1.5, 3.4, 1.25, fill=c, line=None, radius=0.08)
    text(s, x + 0.2, 1.55, 3.0, 1.15, [{"t": h, "bold": True, "color": WHITE, "size": 15}, {"t": b, "color": WHITE, "size": 12}], anchor="m")
    if i < 2:
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 3.47), Inches(1.95), Inches(0.46), Inches(0.36))
        a.fill.solid(); a.fill.fore_color.rgb = rgb(GRAY); a.line.fill.background()
y0 = card(s, 0.89, 3.0, 5.64, 3.35, head="Exposición de detección (E)")
text(s, 1.12, y0, 5.2, 2.7, [
    {"t": "Para cada distrito de origen y mes: qué proporción de sus salidas históricas iba a distritos de llegada con monitoreo activo en los últimos tres meses.", "size": 12, "after": 8},
    {"t": "Proporciones calculadas con 2018–2023 y congeladas.", "bullet": True, "size": 12},
    {"t": "Activo: al menos un registro de llegada entre t−2 y t. Solo usa información pasada.", "bullet": True, "size": 12},
    {"t": "E = 1: todo lo que sale de ese distrito se vería; E = 0: nada se vería.", "bullet": True, "size": 12}], line=1.05)
table(s, 6.8, 3.0, [2.3, 1.08, 1.08, 1.18], [
    ["Exposición por periodo", "Percentil 10", "Percentil 25", "Mediana"],
    ["2016–2017", "0,09", "0,32", "0,94"],
    ["2018–2023 (desarrollo)", "0,48", "0,97", "1,00"],
    ["2024–2026 (prueba)", "0,17", "0,63", "0,99"]], size=11.5, row_h=0.45)
text(s, 6.8, 4.95, 5.64, 1.3, [{"t": "La pérdida de detección desde 2024 se concentra en el noroeste y el centro: Berbera y Gebiley no tienen ningún mes con E ≥ 0,8 en el periodo de prueba.", "size": 12, "color": DARK}], line=1.05)
notes(s, [
    "[14:00 – 15:30]",
    "La segunda decisión resuelve un problema práctico. La red no registra ceros. Si un distrito no aparece en un mes, puede ser que nadie saliera o que nadie lo registrara.",
    "Arriba está el mecanismo. Las personas salen de un distrito de origen y solo quedan registradas si llegan a un distrito donde hay un punto de monitoreo activo. Por eso, si un origen se ve o no depende de qué puntos de llegada están funcionando, no de si el origen tiene monitores.",
    "Para medirlo construí una exposición de detección. Para cada distrito de origen y mes, es la proporción de sus salidas históricas que iban a distritos de llegada que tuvieron actividad en los últimos tres meses. Las proporciones se calculan con 2018 a 2023 y quedan congeladas, y la actividad solo mira el pasado, así que no hay información del futuro. Si la exposición vale uno, todo lo que sale de ese distrito se vería; si vale cero, nada.",
    "La tabla muestra que en el periodo de desarrollo la detección es casi completa: la mediana es 1. Pero en 2024 a 2026 el percentil 10 cae a 0,17. La pérdida se concentra en distritos concretos, sobre todo del noroeste y del centro. Por ejemplo, Berbera y Gebiley no tienen ningún mes con buena detección en el periodo de prueba. Para esos distritos, un mes vacío no puede leerse como cero.",
])

# ---------------- ADR-0002 (2/2)
s = content("ADR-0002 · La regla y los distritos")
table(s, 0.89, 1.45, [3.55, 1.0, 1.0, 1.0, 1.0], [
    ["Regla para un mes sin registros", "Celdas usadas desarrollo", "Celdas usadas prueba", "Ceros imputados desarrollo", "Ceros imputados prueba"],
    ["R0 · Solo meses con registro", "89 %", "75 %", "0", "0"],
    ["R1 · Todo mes vacío es cero", "100 %", "100 %", "10,7 %", "24,6 %"],
    [[("R2 · Cero si E ≥ 0,8; si no, faltante", {"bold": True, "color": TEAL})], "95 %", "86 %", "6,5 %", "12,0 %"]],
    size=11.5, head_size=10.5, row_h=0.55, head_h=0.65)
text(s, 0.89, 4.1, 7.55, 2.2, [
    {"t": "R0 excluye justo los meses tranquilos: el modelo nunca vería la calma.", "bullet": True, "size": 12},
    {"t": "R1 haría que una cuarta parte del periodo de prueba fueran ceros, muchos por falta de monitoreo: un modelo «acertaría» que no hay desplazamiento cuando solo no hay observación.", "bullet": True, "size": 12},
    {"t": "R2 separa un cero creíble de un mes no observado, usando solo información pasada.", "bullet": True, "size": 12}], line=1.05)
y0 = card(s, 8.7, 1.45, 3.74, 4.85, head="Decisión")
dot_items(s, 8.93, y0, 3.35, [
    ("Regla R2", "con umbral 0,8 fijado de antemano; 0,6 y 0,9 como sensibilidad.", 0.8),
    ("S2: 52 distritos", "con buena detección en al menos el 80 % de los meses de 2018–2023.", 0.8),
    ("S1 (76) y S3 (32)", "solo como sensibilidad; S3 usa el periodo de prueba para elegir.", 0.8),
    ("Mensual", "encaja con la anticipación de sequía de 1 a 3 meses.", 0.6)], size=11.5)
siglas(s, "E, exposición de detección; R0–R2, reglas consideradas; S1–S3, conjuntos de distritos (S2 es el principal).")
notes(s, [
    "[15:30 – 17:00]",
    "Con la exposición comparé tres reglas para un mes sin registros.",
    "La regla R0 usa solo los meses con registro. El problema es que excluye justo los meses tranquilos, y el modelo nunca vería la calma.",
    "La regla R1 trata todo mes vacío como cero. Parece simple, pero en el periodo de prueba una cuarta parte de las celdas serían ceros, y muchos se deben a la falta de monitoreo, no a la falta de desplazamiento. Un modelo parecería acertar que no hay desplazamiento cuando en realidad no hay observación.",
    "La regla R2, la elegida, considera cero un mes vacío solo si la exposición de detección es 0,8 o más; si no, el mes queda como faltante y no se usa ni para entrenar ni para evaluar. El umbral de 0,8 se fijó antes de cualquier modelo, y reportaré 0,6 y 0,9 como sensibilidad.",
    "La regla define también el conjunto principal de distritos, al que llamo S2: los 52 distritos con buena detección en al menos el 80 % de los meses de 2018 a 2023. Se define solo con el periodo de desarrollo. El conjunto completo de 76 distritos, S1, y el de 32 distritos estables también en prueba, S3, quedan como sensibilidad; S3 no puede ser el principal porque usa el periodo de prueba para elegir los distritos.",
    "Y la resolución es mensual, porque la anticipación de sequías se mueve entre uno y tres meses.",
])

# ---------------- ADR-0003 timeline
s = content("ADR-0003 · Qué se sabe el día de la predicción")
months = [("t−2", "Último mes de desplazamiento publicado", NAVY, WHITE),
          ("t−1", "Todavía no publicado", PALE, GRAY),
          ("t", "Día 1: se hace la predicción", TEAL, WHITE),
          ("t+1", "Mes que se predice (h = 2)", ORANGE, WHITE)]
for i, (m, l, f, c) in enumerate(months):
    x = 0.89 + i * 2.93
    rect(s, x, 1.5, 2.75, 1.6, fill=f, line=None if f != PALE else LINE, radius=0.06)
    text(s, x + 0.15, 1.55, 2.45, 0.7, [{"t": m, "bold": True, "color": c if f != PALE else NAVY, "size": 26, "align": "c"}], anchor="m")
    text(s, x + 0.15, 2.25, 2.45, 0.8, [{"t": l, "color": c, "size": 12, "align": "c", "bold": True}], anchor="m", line=1.0)
y0 = card(s, 0.89, 3.35, 5.64, 2.95, head="Definiciones")
dot_items(s, 1.14, y0, 5.2, [
    ("Origen:", "primer día del mes t.", 0.3),
    ("Latencia:", "el desplazamiento llega publicado hasta t−2; se comprobó con dos descargas.", 0.55),
    ("Horizonte h:", "meses desde el último dato conocido. h = 2 es el mes siguiente: un mes de antelación.", 0.55),
    ("Otros:", "h = 1 (mes en curso) y h = 3 como secundarios.", 0.3)], size=12)
y0 = card(s, 6.8, 3.35, 5.64, 2.95, head="Por qué h = 2 es el principal")
text(s, 7.03, y0, 5.2, 2.2, [
    {"t": "Da un mes de margen, coherente con la activación ante sequía, que se hace de 1 a 3 meses antes del pico.", "bullet": True, "size": 12},
    {"t": "Un solo horizonte principal evita comparaciones múltiples en la prueba confirmatoria.", "bullet": True, "size": 12},
    {"t": "Cada predictor entra solo con lo publicado antes del día 1 del mes t.", "bullet": True, "size": 12}], line=1.05)
notes(s, [
    "[17:00 – 18:30]",
    "La tercera decisión define la tarea predictiva. Es la que más conviene entender bien, así que la explico en cuatro partes. La primera es qué se sabe el día de la predicción.",
    "La predicción se hace el primer día de cada mes; a ese mes lo llamo t. Ese día, el último mes de desplazamiento publicado es t menos 2. Lo comprobé con dos descargas, el 3 de octubre y el 9 de diciembre: en ambas faltaban los dos últimos meses. El mes t menos 1 todavía no está publicado.",
    "El mes que se predice es t más 1, el mes siguiente. Como el horizonte se cuenta desde el último dato conocido, t menos 2, ese mes corresponde a un horizonte de dos meses, h igual a 2. En la práctica, da un mes de margen para actuar.",
    "¿Por qué este horizonte? Porque es coherente con los marcos de acción anticipatoria ante sequía en Somalia, que activan entre uno y tres meses antes del pico. Y porque fijar un solo horizonte principal evita hacer muchas comparaciones y quedarse con la que salga mejor. Los horizontes de uno y tres meses se reportan como secundarios.",
    "Y la regla para todos los predictores es la misma: solo entra lo que estaba publicado antes del día 1 del mes t.",
])

# ---------------- ADR-0003 periods
s = content("ADR-0003 · Tres periodos de evaluación")
# timeline 2018 .. 2027
x0, x1, y = 0.89, 12.44, 1.55
yrs = list(range(2018, 2028))
span = x1 - x0
def X(yr, mo=1):
    return x0 + span * ((yr - 2018) + (mo - 1) / 12) / 10
for yr in yrs:
    text(s, X(yr) , y, 1.0, 0.3, [{"t": str(yr), "size": 11, "color": GRAY}])
bars = [("Entrenamiento inicial", 2018, 1, 2020, 1, PALE, NAVY), ("V1 · desarrollo", 2020, 1, 2024, 1, NAVY, WHITE),
        ("V2 · confirmatoria", 2024, 1, 2026, 9, TEAL, WHITE), ("V3", 2026, 9, 2027, 12, ORANGE, WHITE)]
for lab, ya, ma, yb, mb, f, c in bars:
    rect(s, X(ya, ma), y + 0.35, X(yb, mb) - X(ya, ma) - 0.03, 0.6, fill=f, line=None if f != PALE else LINE, radius=0.1)
    text(s, X(ya, ma) + 0.1, y + 0.35, X(yb, mb) - X(ya, ma) - 0.2, 0.6, [{"t": lab, "bold": True, "color": c, "size": 11.5}], anchor="m")
table(s, 0.89, 2.85, [1.9, 3.1, 3.35, 3.2], [
    ["Periodo", "Orígenes de predicción", "Para qué", "Regla"],
    ["V1 · desarrollo", "Enero de 2020 a diciembre de 2023", "Elegir modelo, familias de predictores y ajustes", "Se reentrena cada mes solo con lo disponible"],
    ["V2 · confirmatoria", "Enero de 2024 a agosto de 2026", "La prueba principal de la tesis", "Una sola vez, con el modelo elegido en V1"],
    ["V3 · prospectiva", "Desde septiembre de 2026 (mínimo 12 meses)", "Replicar con datos que aún no existían", "Descarga del PSMN el día 1 de cada mes"]],
    size=11.5, row_h=0.62)
callout(s, 5.55, "Nunca se mezclan meses al azar: con datos que dependen en el tiempo y el espacio, eso inflaría el desempeño.", size=12)
siglas(s, "V1–V3, periodos de evaluación; PSMN, Protection and Solutions Monitoring Network de ACNUR.")
notes(s, [
    "[18:30 – 20:00]",
    "La segunda parte de esta decisión son los periodos de evaluación. Hay tres, y no se mezclan.",
    "V1 es el periodo de desarrollo. Simulo que hago una predicción el primer día de cada mes, desde enero de 2020 hasta diciembre de 2023. En cada mes, el modelo se reentrena solo con lo que estaría disponible ese día, empezando con datos desde 2018. Esto se llama origen móvil con ventana creciente. Aquí es donde se elige el modelo, qué familias de predictores usar y sus ajustes.",
    "V2 es la prueba confirmatoria, de enero de 2024 a agosto de 2026. Se usa una sola vez, con el único modelo elegido en V1. Es la prueba principal de la tesis. Quiero ser transparente: de V2 ya miré la cobertura y los totales de desplazamiento, pero nunca su relación con ningún predictor.",
    "V3 es la réplica prospectiva: meses que todavía no existían cuando se congele el protocolo, desde septiembre de 2026. Para eso descargo los datos de la red el primer día de cada mes y guardo cada versión. Necesita al menos doce meses.",
    "Una aclaración de método: nunca mezclo meses al azar para validar, como se hace en otros problemas. Con datos que dependen en el tiempo y en el espacio, eso daría un desempeño artificialmente bueno.",
])

# ---------------- ADR-0003 references
s = content("ADR-0003 · Las referencias que hay que superar")
table(s, 0.89, 1.45, [1.05, 3.1, 5.0, 2.4], [
    ["Código", "Nombre", "Cómo predice", "Papel"],
    ["B0", "Persistencia", "Repite el último valor conocido del distrito (mes t−2)", "Referencia ingenua"],
    ["B1", "Media estacional", "Media del mismo mes calendario en los años anteriores", "Referencia ingenua"],
    ["B2", "Media del distrito", "Media histórica del distrito antes del origen", [("Comparador de la métrica 2 (picos)", {"bold": True, "color": TEAL})]],
    ["B3", "Modelo lineal con historia", "Regresión sobre el logaritmo con el distrito, el mes del año y los valores recientes del propio desplazamiento", [("Comparador de la métrica 1 (error)", {"bold": True, "color": TEAL})]]],
    size=11.5, row_h=0.6)
y0 = card(s, 0.89, 4.75, 11.55, 1.6, head="Cómo se fijaron")
dot_items(s, 1.14, y0, 11.1, [
    ("Ajustadas solo en V1", "y congeladas el 5 de octubre de 2026, con su código y la huella digital de sus resultados.", 0.3),
    ("Comparador por métrica:", "en V1, B3 empata con B2 en error, pero B2 anticipa mejor los picos; se usa la más exigente en cada caso.", 0.3)], size=12)
notes(s, [
    "[20:00 – 21:30]",
    "La tercera parte son las referencias, el listón que los modelos con predictores tienen que superar. Las llamo B0 a B3.",
    "B0 es la persistencia: repite el último valor conocido del distrito. B1 es la media estacional: la media del mismo mes del año en los años anteriores. B2 es la media histórica del distrito. Y B3 es un modelo lineal sobre el logaritmo del desplazamiento que usa el distrito, el mes del año y los valores recientes del propio desplazamiento. Es decir, B3 resume todo lo que se puede predecir solo con la historia.",
    "Las cuatro se ajustaron únicamente en el periodo de desarrollo y quedaron congeladas el 5 de octubre de 2026, con su código y la huella digital de sus resultados.",
    "Un detalle importante: en el periodo de desarrollo, B3 y B2 empatan en el error, pero la media del distrito, B2, anticipa mejor los picos. Por eso decidí usar en cada métrica la referencia más exigente: B3 para el error y B2 para los picos. Esto sube el listón, y lo fijé antes de mirar el periodo de prueba.",
])

# ---------------- ADR-0003 metrics
s = content("ADR-0003 · Cómo se mide el éxito: dos métricas en orden")
y0 = card(s, 0.89, 1.45, 5.64, 4.0, head="Métrica 1 · Error en escala logarítmica")
text(s, 1.12, y0, 5.2, 3.3, [
    {"t": "Error absoluto medio (MAE) sobre log(1 + personas).", "bold": True, "color": NAVY, "size": 13, "after": 6},
    {"t": "El logaritmo evita que un solo pico de 200.000 personas domine el promedio.", "bullet": True, "size": 12},
    {"t": "Habilidad = 1 − error del modelo / error de B3.", "bullet": True, "size": 12},
    {"t": "0 significa igual que B3; 0,10 significa un 10 % menos de error.", "bullet": True, "size": 12},
    {"t": "Éxito: habilidad mayor que 0 con su intervalo de confianza del 95 % por encima de 0.", "bullet": True, "size": 12}], line=1.05)
y0 = card(s, 6.8, 1.45, 5.64, 4.0, head="Métrica 2 · Anticipación de picos")
text(s, 7.03, y0, 5.2, 3.3, [
    {"t": "Puntuación de Brier del evento «pico».", "bold": True, "color": NAVY, "size": 13, "after": 6},
    {"t": "Pico: el mes supera el percentil 90 del propio distrito en 2018–2023 (umbral congelado).", "bullet": True, "size": 12},
    {"t": "Brier: error cuadrático entre la probabilidad predicha y lo ocurrido (1 si hubo pico, 0 si no). Cuanto menor, mejor.", "bullet": True, "size": 12},
    {"t": "Habilidad frente a B2, con el mismo criterio de éxito.", "bullet": True, "size": 12}], line=1.05)
callout(s, 5.6, "Prueba jerárquica: la métrica 2 solo se evalúa si la métrica 1 tiene éxito. Así no se busca «alguna métrica que salga bien».", size=12)
siglas(s, "MAE, error absoluto medio (mean absolute error); log, logaritmo natural; B2 y B3, referencias de la diapositiva anterior.")
notes(s, [
    "[21:30 – 23:30]",
    "La cuarta parte son las métricas. Hay dos y se evalúan en orden.",
    "La primera es el error absoluto medio, que se abrevia MAE, calculado sobre el logaritmo de uno más el número de personas. Uso el logaritmo porque la variable es muy asimétrica: sin él, un solo mes con doscientas mil personas dominaría todo el promedio. El resultado se expresa como habilidad: uno menos el error del modelo dividido por el error de B3. Si vale cero, el modelo es igual que la referencia; si vale 0,10, comete un diez por ciento menos de error. El criterio de éxito es que la habilidad sea mayor que cero y que su intervalo de confianza del 95 % quede entero por encima de cero.",
    "La segunda métrica se centra en lo que interesa a la acción anticipatoria: los picos. Defino pico como un mes que supera el percentil 90 del propio distrito, calculado con 2018 a 2023 y congelado. El modelo da una probabilidad de pico, y la puntuación de Brier mide el error cuadrático entre esa probabilidad y lo que ocurrió, que vale uno si hubo pico y cero si no. Cuanto menor, mejor. También se expresa como habilidad, en este caso frente a B2.",
    "La prueba es jerárquica: la segunda métrica solo se evalúa si la primera tiene éxito. Así evito el problema de probar muchas métricas y quedarme con la que salga bien.",
    "Los intervalos de confianza se calculan remuestreando bloques de distritos y de meses, para respetar la dependencia entre observaciones.",
])

# ---------------- what the references taught
s = content("Lo que enseñaron las referencias en octubre")
stats = [("1 %", "de las celdas distrito-mes reúne el 44 % de las personas desplazadas"),
         ("5 %", "de las celdas reúne el 72 %"),
         ("41", "meses con cinco o más distritos en pico a la vez: los picos son comunes, no aislados")]
for i, (v, l) in enumerate(stats):
    x = 0.89 + i * 3.93
    rect(s, x, 1.45, 3.69, 1.75, fill=WHITE, radius=0.04)
    text(s, x + 0.2, 1.52, 3.3, 0.7, [{"t": v, "bold": True, "color": TEAL, "size": 30}], anchor="m")
    text(s, x + 0.2, 2.25, 3.3, 0.9, [{"t": l, "size": 12, "color": DARK}], line=1.0)
y0 = card(s, 0.89, 3.4, 5.64, 2.95, head="Cambios que se hicieron")
text(s, 1.12, y0, 5.2, 2.3, [
    {"t": "Todos los modelos dan una distribución completa, no un solo número: una t de Student sobre el logaritmo, con la misma calibración para todos.", "bullet": True, "size": 12},
    {"t": "B3 pasó de binomial negativa a modelo lineal sobre el logaritmo, porque la binomial negativa no se ajustaba a estas colas.", "bullet": True, "size": 12},
    {"t": "Sin modelos de regímenes ocultos: no se pueden estimar con unos 70 meses por distrito.", "bullet": True, "size": 12}], line=1.0)
y0 = card(s, 6.8, 3.4, 5.64, 2.95, head="Lo que no pueden hacer")
text(s, 7.03, y0, 5.2, 2.3, [
    {"t": "Las referencias subestiman los meses altos: entre el 14 % y el 18 % de las observaciones cae en el 10 % superior de lo previsto (debería ser el 10 %).", "bullet": True, "size": 12},
    {"t": "El intervalo del 80 % acierta entre el 72 % y el 77 % de las veces.", "bullet": True, "size": 12},
    {"t": "Es lo esperable: con solo la historia no se puede anticipar un pico causado por un shock. Ese es el hueco que deben llenar los predictores.", "bullet": True, "size": 12, "bold": True}], line=1.0)
notes(s, [
    "[23:30 – 25:00]",
    "Antes de cerrar esta decisión, les cuento qué aprendí al ajustar las referencias en octubre, porque explica dos cambios del diseño.",
    "Primero, el desplazamiento está muy concentrado: el uno por ciento de las combinaciones de distrito y mes reúne el 44 % de todas las personas desplazadas, y el cinco por ciento reúne el 72 %. Y los picos no son aislados: hay 41 meses con cinco o más distritos en pico a la vez. Es un flujo de fondo con picos provocados por shocks comunes.",
    "Eso llevó a dos cambios. Todos los modelos, referencias incluidas, producen una distribución completa y no solo un número, con la misma forma: una distribución t de Student sobre el logaritmo. Así, si un modelo mejora, la mejora viene de la información y no de una calibración distinta. Y B3 pasó de ser una binomial negativa a un modelo lineal sobre el logaritmo, porque la binomial negativa no se ajustaba a estas colas. También descarté modelos de regímenes ocultos: con unos setenta meses por distrito no se pueden estimar.",
    "A la derecha, lo que las referencias no pueden hacer. Subestiman los meses altos: entre el 14 y el 18 % de las observaciones cae en el diez por ciento superior de lo previsto, cuando debería ser el diez por ciento. Y su intervalo del 80 % acierta entre el 72 y el 77 % de las veces.",
    "Esto no es un fallo técnico: con solo la historia es imposible anticipar un pico provocado por una sequía o una ofensiva. Y es exactamente el hueco que deberían llenar los predictores.",
])

# ---------------- ADR-0004 families
s = content("ADR-0004 · Con qué información: cuatro familias")
table(s, 0.89, 1.45, [2.55, 4.0, 2.0], [
    ["Familia", "Qué mide", "Fuente principal"],
    ["F1 · Clima observado", "Déficit de lluvia, vegetación, humedad del suelo y calor", "CHIRPS, ERA5-Land, MODIS"],
    ["F2 · Índices oceánicos", "El Niño y el dipolo del océano Índico, que modulan las lluvias", "NOAA"],
    ["F3 · Conflicto", "Eventos y víctimas por tipo, en el distrito y sus vecinos", "ACLED"],
    ["F4 · Vulnerabilidad", "Inseguridad alimentaria, precios de mercado, población y medios de vida", "FEWS NET, FSNAU, WorldPop"]],
    size=11.5, row_h=0.72)
y0 = card(s, 9.7, 1.45, 2.74, 4.2, head="Reglas")
text(s, 9.9, y0, 2.4, 4.2, [
    {"t": "Cada dato entra con su fecha de publicación, no con la del periodo que describe.", "bullet": True, "size": 11},
    {"t": "Normales climáticas de 1981–2017: nada del periodo de estudio.", "bullet": True, "size": 11},
    {"t": "Lista cerrada de transformaciones, fijada antes.", "bullet": True, "size": 11},
    {"t": "Conflicto: su aporte es una cota optimista.", "bullet": True, "size": 11},
    {"t": "Las activaciones de acción anticipatoria solo se anotan.", "bullet": True, "size": 11}], line=1.0)
text(s, 0.89, 4.95, 8.55, 0.7, [{"t": "Una quinta familia, la hidrología de los ríos Juba y Shabelle (SWALIM), queda como exploratoria: depende de que lleguen los datos.", "size": 12, "color": GRAY, "italic": True}], line=1.05)
siglas(s, "CHIRPS, Climate Hazards Group InfraRed Precipitation with Station data; ERA5-Land, reanálisis terrestre del Centro Europeo de Previsiones Meteorológicas a Medio Plazo; MODIS, Moderate Resolution Imaging Spectroradiometer; NOAA, Administración Nacional Oceánica y Atmosférica de EE. UU.; ACLED, Armed Conflict Location & Event Data; FEWS NET, Famine Early Warning Systems Network; FSNAU, Food Security and Nutrition Analysis Unit de la FAO (Organización de las Naciones Unidas para la Alimentación y la Agricultura) en Somalia; SWALIM, Somalia Water and Land Information Management.")
notes(s, [
    "[25:00 – 26:30]",
    "La cuarta decisión fija con qué información y con qué modelos. Primero, la información, organizada en cuatro familias.",
    "La primera familia es el clima observado: déficit de lluvia, estado de la vegetación, humedad del suelo y temperatura. Viene de CHIRPS, que es una estimación de lluvia por satélite y estaciones; de ERA5-Land, el reanálisis del Centro Europeo de Previsiones Meteorológicas a Medio Plazo; y de MODIS, un sensor de satélite que da el índice de vegetación.",
    "La segunda son dos índices oceánicos: El Niño y el dipolo del océano Índico, que modulan las lluvias en el Cuerno de África. Los publica la NOAA, la agencia oceánica y atmosférica de Estados Unidos.",
    "La tercera es el conflicto: eventos y víctimas por tipo, en el distrito y en sus vecinos, de la base de datos ACLED, Armed Conflict Location and Event Data.",
    "La cuarta es la vulnerabilidad: inseguridad alimentaria de la red FEWS NET de alerta temprana contra hambrunas, precios de mercado de FSNAU, la unidad de análisis de seguridad alimentaria y nutrición de la FAO, la Organización de las Naciones Unidas para la Alimentación y la Agricultura, en Somalia, y población y medios de vida.",
    "A la derecha están las reglas. Cada dato entra con su fecha de publicación, no con la del periodo que describe. Las normales climáticas se calculan con 1981 a 2017, para que nada del periodo de estudio entre en la normalización. La lista de transformaciones se fijó de antemano. Para el conflicto, ACLED solo ofrece una versión revisada a posteriori y no la que existía en tiempo real, así que su aporte se reportará como una cota optimista. Y las activaciones de acción anticipatoria nunca son predictor, solo una anotación.",
    "La hidrología de los ríos, de SWALIM, el sistema de información de agua y tierra de Somalia, queda como exploratoria.",
])

# ---------------- ADR-0004 models
s = content("ADR-0004 · Con qué modelos: tres niveles")
models = [("M1 · Lineal", NAVY, "La estructura de B3 más un indicador por proceso (lluvia, vegetación, calor, océanos, conflicto, inseguridad alimentaria, precios).",
           "Pocos parámetros; muestra directamente qué aporta cada familia."),
          ("M2 · Jerárquico", TEAL, "Como M1, pero el peso del clima y del conflicto puede variar según el sistema de vida: pastoral, agropastoral, ribereño o urbano.",
           "Una sequía puede pesar distinto en zonas pastorales que ribereñas, sin estimar un modelo por distrito."),
          ("M3 · Árboles potenciados", ORANGE, "LightGBM: suma de muchos árboles de decisión pequeños que capturan relaciones no lineales e interacciones, como sequía y conflicto juntos.",
           "Más flexible, pero con más riesgo de sobreajuste; por eso tiene una rejilla pequeña de ajustes.")]
for i, (h, c, a, b) in enumerate(models):
    x = 0.89 + i * 3.93
    rect(s, x, 1.45, 3.69, 4.2, fill=WHITE, radius=0.03)
    rect(s, x, 1.45, 3.69, 0.55, fill=c, line=None, radius=0.1)
    text(s, x + 0.22, 1.45, 3.3, 0.55, [{"t": h, "bold": True, "color": WHITE, "size": 15}], anchor="m")
    text(s, x + 0.22, 2.15, 3.25, 1.9, [{"t": a, "size": 12, "color": DARK}], line=1.05)
    text(s, x + 0.22, 4.1, 3.25, 1.45, [{"t": b, "size": 11.5, "color": GRAY, "italic": True}], line=1.05)
callout(s, 5.8, "Descartados como modelo principal: aprendizaje profundo y redes espacio-temporales. Con unas 3.700 observaciones dependientes y pocos episodios de pico, no se justifican.", size=12, h=0.6)
siglas(s, "M1–M3, modelos candidatos; B3, referencia lineal con historia; LightGBM, Light Gradient Boosting Machine.")
notes(s, [
    "[26:30 – 27:30]",
    "Y los modelos. Hay tres, de complejidad creciente, y los explico con más detalle en el bloque del pre-registro.",
    "M1 es un modelo lineal: toma la misma estructura de B3 y le añade un indicador por cada proceso, como la lluvia, la vegetación, el calor, los índices oceánicos, el conflicto, la inseguridad alimentaria y los precios. Tiene pocos parámetros y muestra directamente qué aporta cada familia.",
    "M2 es jerárquico. Es igual que M1, pero permite que el peso del clima y del conflicto cambie según el sistema de vida del distrito: pastoral, agropastoral, ribereño o urbano. La idea es que una sequía puede afectar de forma distinta a un distrito pastoral que a uno ribereño, sin llegar a estimar un modelo por distrito, para lo que no hay datos suficientes.",
    "M3 es LightGBM, siglas de Light Gradient Boosting Machine, un método de árboles de decisión potenciados: suma muchos árboles pequeños y puede capturar relaciones no lineales e interacciones, por ejemplo una sequía que coincide con conflicto. Es el más flexible, y por eso también el que más riesgo tiene de ajustarse al ruido.",
    "Descarté como modelo principal el aprendizaje profundo y las redes espacio-temporales. Con unas 3.700 observaciones que dependen entre sí y pocos episodios de pico, no hay justificación metodológica para ellos.",
])

# =====================================================================================================  02 STATE OF THE ART
d = divider("02", "Estado del arte", "Qué se ha publicado en 2023–2026 y dónde está el hueco")
notes(d, ["[27:30]", "Paso brevemente al estado del arte."])

s = content("Trabajos más cercanos y qué les falta")
table(s, 0.89, 1.45, [3.0, 4.35, 4.2], [
    ["Trabajo", "Qué hace", "Qué le falta respecto a la tesis"],
    ["Project Jetson (ACNUR, desde 2017)", "Pronóstico de llegadas mensuales en 18 regiones, a 1–3 meses", "Escala regional; sin evaluación publicada con la latencia real"],
    ["Thalheimer et al. (2023)", "Efectos de clima y conflicto con la red de ACNUR, 2016–2018", "Mide asociación, no predicción fuera de muestra"],
    ["Zens y Thalheimer (2025)", "Modelo bayesiano de corto plazo", "Solo conflicto"],
    ["Tárraga et al. (2024)", "Descubrimiento causal con la red de ACNUR, semanal por distrito", "Sin evaluación fuera de muestra ni incertidumbre de la medición"],
    ["ACNUR y LIST (2025–)", "Pronóstico de desplazamiento por inundación con la misma red", "Solo inundación; no se localizó un artículo revisado"],
    ["CLIFDEW-GRID (ACNUR, 2026)", "Aprendizaje automático en rejilla para África", "Desplazamiento entre países; falla en los picos"],
    ["OIM y DRC (2026)", "Proyecciones trimestrales por distrito", "Sin verificación publicada"]], size=11, row_h=0.52)
siglas(s, "ACNUR, Alto Comisionado de las Naciones Unidas para los Refugiados; LIST, Luxembourg Institute of Science and Technology; OIM, Organización Internacional para las Migraciones; DRC, Danish Refugee Council (Consejo Danés para los Refugiados).")
notes(s, [
    "[27:30 – 29:30]",
    "Revisé la carpeta de bibliografía del proyecto y busqué literatura de 2025 y 2026. Estos son los siete trabajos más cercanos.",
    "El antecedente directo es Project Jetson, de ACNUR, que desde 2017 pronostica llegadas mensuales en 18 regiones con uno a tres meses de antelación. Trabaja a escala regional y no encontré una evaluación publicada con la latencia real de los datos.",
    "Thalheimer y coautores, en 2023, usan la misma red de ACNUR, pero estiman asociaciones, no predicción fuera de muestra. Zens y Thalheimer, en 2025, hacen predicción de corto plazo, pero solo con conflicto.",
    "El más cercano en datos es Tárraga y coautores, de 2024: usan la red por distrito y casi los mismos predictores, pero hacen descubrimiento causal y no evalúan la predicción fuera de muestra.",
    "Hay además un trabajo en curso de ACNUR con el Luxembourg Institute of Science and Technology que pronostica desplazamiento por inundación con la misma red. No encontré un artículo revisado. Es un competidor directo, y eso es un argumento para publicar pronto.",
    "CLIFDEW-GRID, también de ACNUR, trabaja con desplazamiento entre países y falla en los picos. Y la OIM con el Consejo Danés para los Refugiados publica proyecciones trimestrales por distrito, sin verificación publicada.",
])

s = content("Qué aporta la tesis")
contribs = [("Evaluación pre-registrada", "con la latencia real de publicación de cada fuente."),
            ("La medición como fuente de incertidumbre", "cobertura de la red, regla de ceros y revisiones de los datos."),
            ("Sequía, inundación y conflicto en un mismo marco", "frente a referencias congeladas antes de mirar."),
            ("Métricas para la acción", "anticipación de picos y calibración, no solo error medio."),
            ("Verificación de disparadores oficiales", "de acción anticipatoria frente al desplazamiento observado.")]
for i, (a, b) in enumerate(contribs):
    y = 1.5 + i * 0.85
    number(s, 0.95, y + 0.08, i + 1)
    text(s, 1.6, y, 10.8, 0.75, [{"runs": [(a + ": ", {"bold": True, "color": NAVY}), (b, {"color": DARK})], "size": 14}], anchor="m")
callout(s, 5.85, "Antes de afirmar novedad en un artículo, repetiré la búsqueda en Scopus y Web of Science.", size=12)
notes(s, [
    "[29:30 – 30:30]",
    "Frente a ese trabajo, la tesis aporta cinco cosas.",
    "Una evaluación pre-registrada que respeta la latencia real de publicación de cada fuente. Ninguno de los trabajos anteriores lo hace.",
    "La medición tratada como fuente de incertidumbre: la cobertura de la red, la regla de ceros y las revisiones de los datos.",
    "Sequía, inundación y conflicto en un mismo marco, comparados con referencias congeladas antes de mirar.",
    "Métricas pensadas para la acción: anticipar picos y estar bien calibrado, no solo el error medio.",
    "Y la verificación de los disparadores oficiales de acción anticipatoria frente al desplazamiento observado.",
    "Una cautela: antes de afirmar novedad en un artículo repetiré la búsqueda de forma sistemática en Scopus y Web of Science.",
])

# =====================================================================================================  03 DATA
d = divider("03", "Datos y limpieza", "Lo que pidieron en la reunión anterior: pasos D1 y D2")
notes(d, ["[30:30]", "Paso al trabajo de desarrollo, empezando por lo que me pidieron: los datos."])

s = content("D1 · Consolidar el código: qué significa")
items = [("Un solo paquete", "Todo el procesamiento, que en octubre estaba en scripts sueltos, vive en un paquete de Python documentado."),
         ("32 pruebas automáticas", "Comprueban la regla de ceros, la ausencia de fuga de información y que los resultados no cambien sin aviso."),
         ("Reproduce octubre", "El paquete reproduce exactamente la variable respuesta y las referencias B0–B3 congeladas."),
         ("Huella digital de cada archivo", "110 archivos originales con su código SHA-256: si un dato cambia, se detecta."),
         ("Diccionarios de datos", "Cada tabla tiene la definición, unidad y fuente de cada columna.")]
for i, (a, b) in enumerate(items):
    y = 1.45 + i * 0.93
    rect(s, 0.89, y, 11.55, 0.83, fill=WHITE if i % 2 else PALE, radius=0.08)
    rect(s, 1.1, y + 0.33, 0.17, 0.17, fill=MINT, line=None, shape=MSO_SHAPE.OVAL)
    text(s, 1.5, y, 3.6, 0.83, [{"t": a, "bold": True, "color": NAVY, "size": 14}], anchor="m")
    text(s, 5.1, y, 7.15, 0.83, [{"t": b, "size": 12, "color": DARK}], anchor="m", line=1.0)
siglas(s, "D1, primer paso del desarrollo; B0–B3, referencias; SHA-256, algoritmo de huella digital (Secure Hash Algorithm de 256 bits).")
notes(s, [
    "[30:30 – 32:00]",
    "El primer paso, D1, fue consolidar el código. Les explico qué significa, porque es la base de la limpieza.",
    "En octubre, el procesamiento estaba repartido en scripts sueltos. Ahora vive en un solo paquete de Python, documentado línea por línea.",
    "El paquete tiene 32 pruebas automáticas. Comprueban, por ejemplo, que la regla de ceros se aplica bien, que ningún predictor usa información del futuro y que los resultados no cambian sin que yo lo sepa.",
    "La prueba más importante es que el paquete reproduce exactamente la variable respuesta y las referencias de octubre. Es decir, la consolidación no cambió nada de lo ya hecho.",
    "Además, cada archivo de datos original tiene una huella digital, un código que se calcula a partir de su contenido con el algoritmo SHA-256, siglas de Secure Hash Algorithm de 256 bits. Son 110 archivos. Si alguien modifica un dato, aunque sea un número, la huella cambia y se detecta.",
    "Y cada tabla tiene su diccionario de datos, con la definición, la unidad y la fuente de cada columna.",
])

s = content("D2 · Fuentes de predictores, actualizadas")
table(s, 0.89, 1.45, [2.35, 4.35, 3.15, 1.7], [
    ["Familia", "Variables", "Fuente", "Datos hasta"],
    ["Historia", "Las mismas variables que B3", "Red de monitoreo de ACNUR (PSMN)", "oct-2026"],
    ["F1 · Clima", "Índice de precipitación estandarizado a 1, 3 y 6 meses; vegetación; humedad del suelo; temperatura máxima", "CHIRPS; ERA5-Land; MODIS", "oct y nov-2026"],
    ["F2 · Océanos", "Índice de El Niño (ONI) e índice del dipolo del Índico (DMI)", "NOAA: CPC y ERSSTv5", "nov-2026"],
    ["F3 · Conflicto", "Eventos y víctimas a 1, 3 y 6 meses, por tipo y en vecinos", "ACLED", "nov-2026"],
    ["F4 · Vulnerabilidad", "Fase de inseguridad alimentaria compatible con la CIF; precios; términos de intercambio", "FEWS NET; FSNAU", "oct-2026"],
    ["F4 · Fijas", "Población y zonas de medios de vida", "WorldPop 2017; FEWS NET 2015", "—"]], size=11, row_h=0.6)
siglas(s, "PSMN, Protection and Solutions Monitoring Network; ONI, Oceanic Niño Index; DMI, Dipole Mode Index; NOAA, Administración Nacional Oceánica y Atmosférica de EE. UU.; CPC, Climate Prediction Center; ERSSTv5, Extended Reconstructed Sea Surface Temperature, versión 5; CIF, Clasificación Integrada de las Fases de la Seguridad Alimentaria (IPC en inglés); demás siglas en el glosario.")
notes(s, [
    "[32:00 – 33:30]",
    "En el paso D2 actualicé todas las fuentes. Esta tabla muestra qué uso y hasta cuándo llegan los datos.",
    "La historia del desplazamiento usa exactamente las mismas variables que la referencia B3. Esto es deliberado: si un modelo mejora a B3, la mejora vendrá de la información nueva y no de usar la historia de otra forma.",
    "En clima, el índice de precipitación estandarizado a uno, tres y seis meses, que es el que usan los disparadores oficiales de sequía en Somalia, más vegetación, humedad del suelo y temperatura máxima. Los océanos son el índice de El Niño, ONI, del Centro de Predicción Climática de la NOAA, y el índice del dipolo del Índico, DMI, que calculé con ERSSTv5, la reconstrucción de la temperatura de la superficie del mar de la NOAA (Extended Reconstructed Sea Surface Temperature, versión 5).",
    "El conflicto viene de ACLED, y la vulnerabilidad de FEWS NET y de los precios de FSNAU. Para inseguridad alimentaria uso la clasificación de FEWS NET compatible con la CIF, la Clasificación Integrada de las Fases de la Seguridad Alimentaria, que en inglés es IPC.",
    "Todo llega hasta octubre o noviembre de 2026. La población es de WorldPop de 2017, el último año antes del periodo de desarrollo, y las zonas de medios de vida son las de FEWS NET de 2015.",
])

s = content("Problema 1 · La extracción de conflicto duplicaba eventos")
stats = [("75.445", "filas en la extracción de ACLED de abril de 2026"), ("39.583", "eventos únicos de Somalia en esa extracción"),
         ("74.699", "eventos contados en la tabla de conflicto de octubre"), ("39.172", "eventos realmente distintos en esa tabla")]
for i, (v, l) in enumerate(stats):
    x = 0.89 + i * 2.93
    rect(s, x, 1.45, 2.75, 1.9, fill=WHITE, radius=0.04)
    text(s, x + 0.18, 1.55, 2.4, 0.75, [{"t": v, "bold": True, "color": ORANGE if i % 2 == 0 else TEAL, "size": 28}], anchor="m")
    text(s, x + 0.18, 2.3, 2.4, 1.0, [{"t": l, "size": 11.5, "color": DARK}], line=1.0)
y0 = card(s, 0.89, 3.55, 5.64, 2.8, head="Efecto y corrección")
text(s, 1.12, y0, 5.2, 2.1, [
    {"t": "La tabla de octubre contaba eventos y víctimas casi dos veces.", "bullet": True, "size": 12},
    {"t": "No afectó a ningún resultado: aún no se había usado en modelos.", "bullet": True, "size": 12},
    {"t": "Se eliminan duplicados por identificador de evento, con una prueba automática, y se reconstruye con la extracción del 9 de diciembre.", "bullet": True, "size": 12}], line=1.05)
y0 = card(s, 6.8, 3.55, 5.64, 2.8, head="Revisión de abril a diciembre")
text(s, 7.03, y0, 5.2, 2.1, [
    {"t": "Sobre los mismos eventos (2015 a marzo de 2026): 18 eliminados, 8 añadidos, 3 con otras víctimas, 17 con otro tipo y 79 con otro distrito.", "bullet": True, "size": 12},
    {"t": "Los cambios de distrito importan a esta escala: por eso el aporte del conflicto es una cota optimista.", "bullet": True, "size": 12}], line=1.05)
siglas(s, "ACLED, Armed Conflict Location & Event Data.")
notes(s, [
    "[33:30 – 35:00]",
    "Paso a los problemas que encontré. El más importante fue en los datos de conflicto de ACLED, Armed Conflict Location and Event Data.",
    "La extracción que descargué en abril de 2026 tenía 75.445 filas, pero solo 39.583 eventos únicos de Somalia: repetía la mayoría. Y la tabla de conflicto que construí en octubre con esa extracción contaba 74.699 eventos, cuando en realidad eran 39.172. Es decir, eventos y víctimas estaban contados casi dos veces.",
    "No afectó a ningún resultado, porque todavía no la había usado en modelos. Pero lo habría hecho. Ahora el paquete elimina los duplicados usando el identificador de cada evento, hay una prueba automática que lo vigila y la tabla se reconstruyó con una extracción nueva, del 9 de diciembre.",
    "Comparar las dos extracciones dio además un resultado útil. Sobre los mismos eventos, de 2015 a marzo de 2026, entre abril y diciembre se eliminaron 18, se añadieron 8, cambiaron las víctimas de 3, el tipo de 17 y el distrito de 79. A escala de distrito y mes, esos cambios de distrito importan. Por eso reportaré el aporte del conflicto como una cota optimista: el modelo ve una versión mejor de la que existía en tiempo real.",
])

s = content("Otros cinco problemas y cómo se resolvieron")
table(s, 0.89, 1.45, [3.35, 3.85, 4.35], [
    ["Problema", "Efecto", "Solución"],
    ["Precios del PMA en HDX: dicen estar actualizados, pero terminan en noviembre de 2021", "No cubren el periodo de prueba", "Precios de FSNAU desde la API pública de FEWS NET: 39 mercados, 2002–2026"],
    ["La CIF oficial en HDX empieza en 2021", "No cubre la mitad del periodo de desarrollo", "Clasificación de FEWS NET compatible con la CIF, una sola serie 2016–2026; la oficial, como sensibilidad"],
    ["El índice del dipolo del Índico de NOAA PSL se detuvo en mayo de 2026", "No cubre la réplica prospectiva", "Recalculado entero con ERSSTv5, sin empalmar fuentes (correlación 0,82 con la anterior)"],
    ["El servidor de CHIRPS cambió de ruta", "La descarga automática fallaba", "Código actualizado; los meses antiguos se reproducen exactamente"],
    ["El tipo de zona de medios de vida de FEWS NET está mal codificado", "Zonas pastorales clasificadas como agropastorales", "Sistema de vida asignado por el nombre oficial de cada zona"]],
    size=11, row_h=0.78)
siglas(s, "PMA, Programa Mundial de Alimentos (WFP); HDX, Humanitarian Data Exchange; API, interfaz de programación de aplicaciones (servicio de datos en línea); CIF, Clasificación Integrada de las Fases de la Seguridad Alimentaria (IPC); NOAA PSL, Physical Sciences Laboratory de la NOAA; ERSSTv5, Extended Reconstructed Sea Surface Temperature v5; CHIRPS, ver glosario.")
notes(s, [
    "[35:00 – 36:30]",
    "Encontré otros cinco problemas, todos resueltos.",
    "Los precios del Programa Mundial de Alimentos publicados en HDX, la plataforma de datos humanitarios de OCHA, indican una actualización reciente, pero los datos terminan en noviembre de 2021. Los sustituí por los precios de FSNAU, que FEWS NET publica en un servicio de datos abierto: 39 mercados entre 2002 y 2026.",
    "La Clasificación Integrada de las Fases de la Seguridad Alimentaria oficial, la CIF, solo está en HDX desde 2021, es decir, la mitad del periodo de desarrollo. Uso la clasificación compatible de FEWS NET, que es una sola serie de 2016 a 2026, y dejo la oficial como análisis de sensibilidad.",
    "El índice del dipolo del Índico que publica el Physical Sciences Laboratory de la NOAA dejó de actualizarse en mayo de 2026. Lo recalculé entero con la base de temperatura del mar ERSSTv5, sin empalmar dos fuentes. La correlación con la serie anterior es de 0,82.",
    "El servidor de CHIRPS cambió de ruta y la descarga fallaba; actualicé el código y comprobé que los meses antiguos se reproducen exactamente.",
    "Y el campo de tipo de zona de medios de vida de FEWS NET está mal codificado: clasificaba zonas pastorales como agropastorales. Asigné el sistema de vida a partir del nombre oficial de cada zona.",
])

s = content("Lo que la limpieza enseña sobre la medición")
y0 = card(s, 0.89, 1.45, 5.64, 4.9, head="Útil para el artículo de medición (P1)")
text(s, 1.12, y0, 5.2, 4.2, [
    {"t": "Dos descargas de la red de ACNUR (3 de octubre y 9 de diciembre): solo cambian tres meses recientes, en un 1 % o menos.", "bullet": True, "size": 12},
    {"t": "La latencia de dos meses se confirma en ambas descargas.", "bullet": True, "size": 12},
    {"t": "Los datos de conflicto se revisan durante años: el mismo evento puede cambiar de distrito.", "bullet": True, "size": 12},
    {"t": "Los datos de lluvia también se reprocesan: 396 de 548 archivos se rehicieron más de un año después (revisión menor).", "bullet": True, "size": 12}], line=1.05)
y0 = card(s, 6.8, 1.45, 5.64, 4.9, head="Limitaciones que se declaran")
text(s, 7.03, y0, 5.2, 4.2, [
    {"t": "Precios: solo la mitad de los distritos tiene mercado propio; entre el 53 % y el 71 % de los valores son medianas de la región. La señal de precios es sobre todo regional.", "bullet": True, "size": 12},
    {"t": "Inseguridad alimentaria: faltan los informes de FEWS NET de febrero y junio de 2025; la antigüedad media del último informe sube a 7,5 meses en 2025.", "bullet": True, "size": 12},
    {"t": "Temperatura: +0,9 desviaciones sobre la normal 1981–2017; en los modelos actuará en parte como tendencia.", "bullet": True, "size": 12}], line=1.05)
siglas(s, "P1, primer artículo (medición); ACNUR, Alto Comisionado de las Naciones Unidas para los Refugiados; FEWS NET, Famine Early Warning Systems Network.")
notes(s, [
    "[36:30 – 38:00]",
    "La limpieza dejó además resultados útiles y limitaciones que hay que declarar.",
    "Para el artículo de medición, que llamo P1: comparé dos descargas de la red de ACNUR, del 3 de octubre y del 9 de diciembre. Solo cambian tres meses recientes, y en un uno por ciento o menos. Las revisiones son pequeñas, y la latencia de dos meses se confirma en ambas. Los datos de conflicto, en cambio, se revisan durante años: un mismo evento puede cambiar de distrito. Y los de lluvia también se reprocesan, aunque la revisión es menor: 396 de 548 archivos se rehicieron más de un año después.",
    "Y tres limitaciones. En precios, solo la mitad de los distritos tiene un mercado propio; entre el 53 y el 71 % de los valores son medianas de la región, así que la señal de precios es sobre todo regional. En inseguridad alimentaria, faltan los informes de FEWS NET de febrero y junio de 2025, por la interrupción del servicio, y la antigüedad media del último informe sube a siete meses y medio ese año; la incluyo como una variable propia. Y la temperatura está casi una desviación típica por encima de la normal de 1981 a 2017, así que en los modelos actuará en parte como una tendencia; lo tendré en cuenta al interpretar.",
])

# =====================================================================================================  04 MATRIX
d = divider("04", "Tabla de predictores sin fuga de información", "Paso D3: qué se sabía al inicio de cada mes")
notes(d, ["[38:00]", "Paso a cómo construí la tabla de predictores sin usar información del futuro."])

s = content("D3 · La tabla de predictores")
stats = [("76", "distritos (el conjunto completo; S2 es un subconjunto de 52)"), ("108", "meses de origen: enero de 2018 a diciembre de 2026"),
         ("8.208", "filas: una por distrito y mes de origen"), ("58", "predictores, sin la variable que se predice")]
for i, (v, l) in enumerate(stats):
    x = 0.89 + i * 2.93
    rect(s, x, 1.45, 2.75, 1.9, fill=WHITE, radius=0.04)
    text(s, x + 0.18, 1.55, 2.4, 0.75, [{"t": v, "bold": True, "color": TEAL, "size": 30}], anchor="m")
    text(s, x + 0.18, 2.3, 2.4, 1.0, [{"t": l, "size": 11.5, "color": DARK}], line=1.0)
y0 = card(s, 0.89, 3.55, 11.55, 2.8, head="Cómo se lee una fila")
text(s, 1.12, y0, 11.1, 2.1, [
    {"t": "Una fila es «lo que se sabía de este distrito el día 1 de este mes»: cada familia entra hasta su último mes publicado ese día.", "bullet": True, "size": 12.5},
    {"t": "Cada fila guarda, por familia, el mes de corte que usó: cualquiera puede comprobarlo.", "bullet": True, "size": 12.5},
    {"t": "La tabla no contiene la variable respuesta: el desplazamiento se une solo en D5, después de congelar el protocolo.", "bullet": True, "size": 12.5}], line=1.05)
notes(s, [
    "[38:00 – 39:30]",
    "El paso D3 fue construir la tabla de predictores que usarán los modelos.",
    "Tiene una fila por distrito y por mes de origen: 76 distritos por 108 meses, de enero de 2018 a diciembre de 2026, lo que da 8.208 filas, con 58 predictores. Uso los 76 distritos para poder hacer los análisis de sensibilidad; el conjunto principal, S2, son 52 de ellos.",
    "La forma de leer una fila es: esto es lo que se sabía de este distrito el primer día de este mes. Cada familia entra solo hasta su último mes publicado ese día.",
    "Además, cada fila guarda, para cada familia, el mes de corte que usó, así que cualquiera puede comprobar que no hay información del futuro.",
    "Y la tabla no contiene la variable que se predice. El desplazamiento se une a esta tabla solo en el paso D5, después de congelar el protocolo.",
])

s = content("Hasta qué mes entra cada fuente el día 1 del mes t")
table(s, 0.89, 1.45, [3.4, 2.3, 5.85], [
    ["Familia", "Último mes que entra", "Evidencia"],
    ["Historia del desplazamiento", "t−2", "Dos descargas de la red de ACNUR, el 3 de octubre y el 9 de diciembre"],
    ["Lluvia, temperatura, humedad, vegetación", "t−2", "Publicación medida: entre 9 y 26 días después de fin de mes"],
    ["Conflicto (ACLED)", "t−1", "Decisión ADR-0003; versión única revisada, interpretada como cota optimista"],
    ["Índices de El Niño y del dipolo", "t−2", "Los de septiembre a noviembre y de noviembre se publicaron el 3 de diciembre"],
    ["Precios de mercado (FSNAU)", "mes del precio + 2", "Regla conservadora, igual que el desplazamiento"],
    ["Informe de FEWS NET", "mes del informe + 2", "El informe de junio de 2019 se publicó el 1 de julio de 2019"]], size=11.5, row_h=0.55)
callout(s, 5.55, "Ejemplo: para predecir el 1 de diciembre de 2026, la lluvia entra hasta octubre y el conflicto hasta noviembre.", size=12)
siglas(s, "t, mes en que se hace la predicción; ACLED, Armed Conflict Location & Event Data; FSNAU, Food Security and Nutrition Analysis Unit; FEWS NET, Famine Early Warning Systems Network; ADR, registro de decisión.")
notes(s, [
    "[39:30 – 41:00]",
    "Esta tabla muestra hasta qué mes entra cada fuente el primer día del mes t, y en qué evidencia me baso.",
    "La historia del desplazamiento entra hasta t menos 2, lo que confirman las dos descargas.",
    "Lluvia, temperatura, humedad del suelo y vegetación también hasta t menos 2. Medí las fechas reales de publicación de los archivos: salen entre 9 y 26 días después de terminar el mes, así que el mes anterior todavía no está disponible el día 1.",
    "El conflicto entra hasta t menos 1, como fija el registro de decisión ADR-0003. Es la familia más delicada, porque solo existe la versión revisada, y por eso su aporte es una cota optimista.",
    "Los índices oceánicos, hasta t menos 2: los últimos se publicaron el 3 de diciembre.",
    "Para precios e informes de FEWS NET uso una regla conservadora: un dato del mes R se usa desde el mes R más 2. Por ejemplo, el informe de junio de 2019 se publicó el 1 de julio.",
    "Un ejemplo concreto: para predecir el 1 de diciembre de 2026, la lluvia entra hasta octubre y el conflicto hasta noviembre.",
])

s = content("Tres controles automáticos")
ctrl = [("1 · Corte por familia", "Ninguna fila de las nueve familias usa un mes posterior a su corte.", "0 violaciones"),
        ("2 · Prueba de truncamiento", "Se borran todos los datos posteriores a un origen y se reconstruye esa fila. Probado en junio de 2021 (desarrollo) y marzo de 2025 (prueba).", "Fila idéntica"),
        ("3 · Concordancia con las referencias", "Las variables de historia coinciden exactamente con las de B0–B3 congeladas en octubre.", "Coincidencia exacta")]
for i, (h, b, r) in enumerate(ctrl):
    x = 0.89 + i * 3.93
    y0 = card(s, x, 1.45, 3.69, 4.3, head=h)
    text(s, x + 0.22, y0, 3.25, 2.4, [{"t": b, "size": 12.5, "color": DARK}], line=1.05)
    rect(s, x + 0.22, 4.75, 3.25, 0.7, fill=LMINT, line=None, radius=0.12)
    text(s, x + 0.22, 4.75, 3.25, 0.7, [{"t": r, "bold": True, "color": TEAL, "size": 15, "align": "c"}], anchor="m")
callout(s, 5.95, "El control 2 es el más exigente: si una fila cambiara al borrar el futuro, estaría usando el futuro.", size=12)
notes(s, [
    "[41:00 – 42:30]",
    "Para asegurar que no hay fuga de información hice tres controles, que ahora son pruebas automáticas.",
    "El primero comprueba que ninguna fila de las nueve familias usa un mes posterior a su corte. Resultado: cero violaciones.",
    "El segundo es el más exigente. Tomo un mes de origen, borro todos los datos posteriores a ese día y reconstruyo la fila desde cero. Si la fila sale distinta, significa que estaba usando información del futuro. Lo probé con un origen del periodo de desarrollo, junio de 2021, y uno del periodo de prueba, marzo de 2025. En los dos casos la fila sale idéntica.",
    "El tercero comprueba que las variables de historia del desplazamiento coinciden exactamente con las de las referencias congeladas en octubre. Así, cualquier mejora frente a ellas vendrá de la información nueva y no de una definición distinta.",
])

# =====================================================================================================  05 PRE-REGISTRATION
d = divider("05", "Pre-registro", "Paso D4: el protocolo de evaluación, fijado antes de ver resultados")
notes(d, ["[42:30]", "Paso al pre-registro, que es lo que les pido aprobar."])

s = content("Qué es un pre-registro y qué se ha visto antes de congelarlo")
y0 = card(s, 0.89, 1.45, 5.64, 4.9, head="Qué es")
text(s, 1.12, y0, 5.2, 4.2, [
    {"t": "Un protocolo que fija por escrito, antes de ver resultados, las hipótesis, los modelos, cómo se elige uno, las métricas y cómo se interpretará cada resultado posible.", "size": 12.5, "after": 8},
    {"t": "Separa lo confirmatorio (decidido antes) de lo exploratorio (decidido después).", "bullet": True, "size": 12},
    {"t": "Evita ajustar el análisis hasta que salga bien.", "bullet": True, "size": 12},
    {"t": "Se congela con fecha y etiqueta en el repositorio; todo cambio posterior se registra como desviación.", "bullet": True, "size": 12}], line=1.05)
y0 = card(s, 6.8, 1.45, 5.64, 4.9, head="Qué se ha visto hasta hoy")
dot_items(s, 7.03, y0, 5.2, [
    ("Datos:", "estructura, cobertura, totales, revisiones y latencias de todas las fuentes.", 0.55),
    ("Modelos:", "solo las referencias B0–B3, y solo en el periodo de desarrollo V1.", 0.55),
    ("Predictores:", "construidos y descritos uno a uno; ninguna correlación ni gráfico con el desplazamiento.", 0.8),
    ("V2:", "solo cobertura y totales; por eso no es «no visto» en sentido estricto. V3 sí lo es.", 0.8)], size=12)
notes(s, [
    "[42:30 – 44:00]",
    "Un pre-registro es un protocolo que fija por escrito, antes de ver resultados, las hipótesis, los modelos, cómo se elegirá uno, las métricas y cómo se interpretará cada resultado posible. Es habitual en ensayos clínicos y cada vez más en ciencias sociales y en predicción.",
    "Su función es separar lo confirmatorio, que se decidió antes, de lo exploratorio, que se decide después de mirar. Y evita la tentación de ajustar el análisis hasta que salga bien. Cuando se congela, queda con fecha y una etiqueta en el repositorio, y cualquier cambio posterior se registra como desviación justificada.",
    "A la derecha, para ser transparente, lo que ya he visto. De los datos: estructura, cobertura, totales, revisiones y latencias. Modelos: solo las referencias, y solo en el periodo de desarrollo. Predictores: los construí y miré sus distribuciones una a una, pero no calculé ninguna correlación ni gráfico con el desplazamiento.",
    "Del periodo de prueba, V2, miré la cobertura y los totales de desplazamiento. Por eso no lo llamo «no visto» en sentido estricto. El periodo prospectivo, V3, sí lo es, y por eso es importante.",
])

s = content("Hipótesis y criterio de éxito")
rect(s, 0.89, 1.45, 11.55, 1.35, fill=NAVY, line=None, radius=0.06)
text(s, 1.15, 1.45, 11.05, 1.35, [{"runs": [("H1 (principal)   ", {"bold": True, "color": MINT}), ("El modelo elegido comete menos error que la referencia lineal B3 al predecir el desplazamiento del mes siguiente, en el periodo de prueba 2024–2026.", {"color": WHITE})], "size": 15}], anchor="m", line=1.05)
rect(s, 0.89, 2.95, 11.55, 1.35, fill=TEAL, line=None, radius=0.06)
text(s, 1.15, 2.95, 11.05, 1.35, [{"runs": [("H2 (solo si H1 se cumple)   ", {"bold": True, "color": LMINT}), ("El modelo elegido anticipa mejor los picos que la referencia B2 (media del distrito).", {"color": WHITE})], "size": 15}], anchor="m", line=1.05)
y0 = card(s, 0.89, 4.5, 11.55, 1.85, head="Criterio de éxito y alcance")
dot_items(s, 1.14, y0, 11.1, [
    ("Éxito:", "habilidad mayor que cero con el intervalo de confianza del 95 % entero por encima de cero (1.000 remuestreos por bloques de distritos y meses).", 0.55),
    ("Alcance:", "52 distritos (S2), predicción a un mes vista (h = 2); los resultados no se generalizan a distritos con baja detección.", 0.55)], size=12)
siglas(s, "H1, H2, hipótesis; B2 y B3, referencias; S2, conjunto principal de distritos; h, horizonte de predicción.")
notes(s, [
    "[44:00 – 45:30]",
    "Las hipótesis son dos, y se prueban en orden.",
    "La hipótesis principal, H1: el modelo elegido comete menos error que la referencia lineal B3 al predecir el desplazamiento del mes siguiente, en el periodo de prueba 2024 a 2026. En otras palabras: ¿clima, conflicto y vulnerabilidad añaden algo a lo que ya dice la historia?",
    "La segunda, H2, solo se prueba si se cumple la primera: el modelo elegido anticipa mejor los picos que la media del distrito, B2. Es la hipótesis que importa para la acción anticipatoria.",
    "El criterio de éxito es el mismo para las dos: la habilidad tiene que ser mayor que cero y su intervalo de confianza del 95 % tiene que quedar entero por encima de cero. El intervalo se obtiene con mil remuestreos por bloques de distritos y de meses.",
    "Y el alcance: los 52 distritos con buena detección y la predicción a un mes vista. No generalizaré los resultados a los distritos donde la red detecta poco, sobre todo en el noroeste.",
])

s = content("Los tres modelos, con detalle")
table(s, 0.89, 1.45, [2.15, 5.6, 3.8], [
    ["Modelo", "Qué incluye", "Ajustes que se prueban"],
    ["M1 · Lineal", "Distrito, mes del año y desplazamiento reciente (como B3) + 14 indicadores: lluvia a 3 meses (propia y de vecinos), vegetación y temperatura máxima; El Niño y dipolo; eventos y víctimas de conflicto (propios y de vecinos); proporción en fase 3 o más de inseguridad alimentaria (actual y proyectada); precio del cereal y del agua; intercambio cabra-cereal", "Ninguno"],
    ["M2 · Jerárquico", "M1, pero el peso del clima y del conflicto varía por sistema de vida (pastoral, agropastoral, ribereño, urbano); cada grupo se acerca a la media global si hay pocos datos", "Cuánto puede alejarse cada grupo de la media global: 2 valores"],
    ["M3 · LightGBM", "Todas las variables, 300 árboles; sin identificador de distrito", "Profundidad, tasa de aprendizaje y mínimo de casos por hoja: 12 combinaciones"]],
    size=11, row_h=1.05)
callout(s, 5.3, "Los tres producen una distribución completa con la misma capa que las referencias: si mejoran, es por la información, no por la calibración.", size=12, h=0.6)
siglas(s, "M1–M3, modelos candidatos; B3, referencia lineal con historia; LightGBM, Light Gradient Boosting Machine (árboles de decisión potenciados).")
notes(s, [
    "[45:30 – 47:30]",
    "Ahora los tres modelos con más detalle.",
    "M1, el lineal, tiene la misma estructura que B3: el distrito, el mes del año y el desplazamiento reciente. A eso le añade 14 indicadores, uno por proceso para no meter variables redundantes: la lluvia acumulada a tres meses, propia y de los distritos vecinos; la vegetación y la temperatura máxima; El Niño y el dipolo del Índico; los eventos y las víctimas de conflicto, propios y de los vecinos; la proporción del distrito en fase 3 o más de inseguridad alimentaria, que es la fase de crisis, tanto actual como proyectada; el precio del cereal y del agua, y los términos de intercambio entre cabra y cereal, es decir, cuánto cereal se compra vendiendo una cabra. No tiene ajustes que elegir.",
    "M2, el jerárquico, es M1 con una diferencia: el peso del clima y del conflicto puede variar según el sistema de vida dominante del distrito. Si un grupo tiene pocos datos, su peso se acerca al promedio global. Se prueban dos valores para cuánto puede alejarse cada grupo de ese promedio.",
    "M3 es LightGBM, con todas las variables y 300 árboles. No incluye el identificador del distrito, para que aprenda de las condiciones y no memorice distritos. Se prueban doce combinaciones de tres ajustes: la profundidad de los árboles, la velocidad de aprendizaje y el mínimo de casos en cada hoja.",
    "Y los tres producen una distribución completa, con la misma capa de calibración que las referencias.",
])

s = content("Cómo se elige el modelo: una sola especificación")
flow = [("75 candidatos", "3 modelos × sus ajustes (15) × 5 conjuntos de familias: todas, o quitando una (sin F1, F2, F3 o F4)", NAVY),
        ("Evaluación en V1", "Habilidad frente a B3 en el periodo de desarrollo, con predicción mes a mes", TEAL),
        ("Regla de sencillez", "Si un candidato más simple no se distingue del mejor, gana el simple: M1 antes que M2 y M2 antes que M3", GREEN),
        ("Una especificación", "Se evalúa en V2 una sola vez. El resultado se reporta sea cual sea", ORANGE)]
for i, (h, b, c) in enumerate(flow):
    x = 0.89 + i * 2.95
    rect(s, x, 1.5, 2.65, 3.35, fill=c, line=None, radius=0.05)
    text(s, x + 0.18, 1.6, 2.3, 0.75, [{"t": h, "bold": True, "color": WHITE, "size": 15}], anchor="m", line=1.0)
    text(s, x + 0.18, 2.4, 2.3, 2.35, [{"t": b, "color": WHITE, "size": 12}], line=1.05)
    if i < 3:
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.68), Inches(3.0), Inches(0.25), Inches(0.35))
        a.fill.solid(); a.fill.fore_color.rgb = rgb(GRAY); a.line.fill.background()
y0 = card(s, 0.89, 5.05, 11.55, 1.3, head=None)
text(s, 1.12, 5.15, 11.1, 1.1, [
    {"runs": [("Ablación: ", {"bold": True, "color": NAVY}), ("quitar una familia y ver cuánto empeora el modelo. Indica qué familia aporta, siempre como importancia predictiva, nunca como causa.", {})], "size": 12.5}], anchor="m", line=1.05)
siglas(s, "V1, periodo de desarrollo; V2, periodo confirmatorio; B3, referencia lineal; F1–F4, familias de predictores; M1–M3, modelos.")
notes(s, [
    "[47:30 – 49:00]",
    "Esta es quizá la regla más importante del protocolo: cómo se elige el modelo.",
    "Hay 75 candidatos. Salen de multiplicar los tres modelos con sus ajustes, que son quince variantes, por cinco conjuntos de predictores: todas las familias, o todas menos una.",
    "Cada candidato se evalúa en el periodo de desarrollo, V1, simulando la predicción mes a mes, y se mide su habilidad frente a B3.",
    "Luego se aplica una regla de sencillez: si un candidato más simple no se distingue estadísticamente del mejor, se elige el simple. M1 va antes que M2, y M2 antes que M3; y dentro de cada uno, el que tenga menos familias.",
    "El resultado es una sola especificación, que se evalúa en el periodo de prueba una sola vez. Y su resultado se reporta sea cual sea. No hay segunda oportunidad.",
    "Abajo explico un término que aparece mucho: ablación. Consiste en quitar una familia de predictores y ver cuánto empeora el modelo. Indica qué familia aporta información, pero siempre como importancia predictiva, nunca como causa.",
])

s = content("Decisiones de construcción que someto a su validación")
dec = [("1 · Índice de precipitación estandarizado, método de McKee",
        "Convierte la lluvia acumulada en una probabilidad, con una distribución gamma ajustada para cada distrito y mes del año con 1981–2017 (con los meses sin lluvia tratados aparte), y la expresa en desviaciones típicas. Es el índice que usan los disparadores oficiales de sequía en Somalia. Un simple valor tipificado de la lluvia distorsionaría las zonas áridas."),
       ("2 · Vecinos solo en seis variables",
        "La media de los distritos vecinos se calcula para lluvia, vegetación, humedad, temperatura, eventos y víctimas a 3 meses. Ponerla en todas duplicaría el número de variables sin una hipótesis que lo justifique."),
       ("3 · Precios con la historia propia del distrito",
        "Se tipifican con los meses anteriores del propio distrito (mínimo 24). La serie empieza en 2016 y no admite una normal fija."),
       ("4 · Días secos consecutivos: se omiten",
        "Requieren lluvia diaria. La lluvia a un mes cubre la señal de corto plazo. Se declara como limitación.")]
for i, (h, b) in enumerate(dec):
    x = 0.89 + (i % 2) * 5.91
    y = 1.45 + (i // 2) * 2.5
    rect(s, x, y, 5.64, 2.35, fill=WHITE, radius=0.04)
    text(s, x + 0.22, y + 0.12, 5.2, 0.55, [{"t": h, "bold": True, "color": NAVY, "size": 13}], line=1.0)
    text(s, x + 0.22, y + 0.72, 5.2, 1.6, [{"t": b, "size": 11.5, "color": DARK}], line=1.05)
notes(s, [
    "[49:00 – 50:30]",
    "Al construir la tabla tuve que tomar cuatro decisiones técnicas que no estaban fijadas en los registros de decisión. Les pido que las validen.",
    "La primera y más importante es cómo calcular el índice de precipitación estandarizado. Uso el método de McKee, que es el estándar. Funciona así: para cada distrito y cada mes del año, ajusto una distribución gamma a la lluvia acumulada de 1981 a 2017, tratando aparte los meses sin lluvia. Con esa distribución, la lluvia de un mes concreto se convierte en una probabilidad, y esa probabilidad se expresa en desviaciones típicas. Un valor de menos dos, por ejemplo, es una sequía severa. Es el índice que usan los disparadores oficiales de sequía en Somalia. La alternativa simple, restar la media y dividir por la desviación típica, distorsiona las zonas áridas, donde la lluvia no sigue una distribución normal.",
    "La segunda: calculo la media de los distritos vecinos solo para seis variables. Ponerla en todas duplicaría el número de variables sin una hipótesis que lo justifique.",
    "La tercera: los precios se tipifican con la historia propia del distrito, con al menos 24 meses previos, porque la serie empieza en 2016 y no permite una normal fija.",
    "Y la cuarta: no construyo los días secos consecutivos, que preveía el registro de decisión, porque requieren lluvia diaria. La lluvia a un mes cubre la señal de corto plazo, y lo declaro como limitación.",
])

s = content("Análisis de sensibilidad y lectura de cada resultado posible")
y0 = card(s, 0.89, 1.45, 4.6, 4.9, head="Sensibilidades (descriptivas)")
text(s, 1.12, y0, 4.15, 4.2, [
    {"t": "Quitar cada familia, con el conflicto como cota optimista.", "bullet": True, "size": 11.5},
    {"t": "Latencia de tres meses en lugar de dos.", "bullet": True, "size": 11.5},
    {"t": "Umbral de detección 0,6 y 0,9; conjuntos de 76 y de 32 distritos.", "bullet": True, "size": 11.5},
    {"t": "Clasificación oficial de la CIF en lugar de la de FEWS NET.", "bullet": True, "size": 11.5},
    {"t": "Otra asignación para el distrito de Badhan.", "bullet": True, "size": 11.5},
    {"t": "Activaciones de acción anticipatoria como anotación.", "bullet": True, "size": 11.5}], line=1.0)
table(s, 5.7, 1.45, [2.45, 4.29], [
    ["Resultado en V2", "Cómo se interpretará"],
    ["H1 y H2 positivas", "Los predictores añaden capacidad a un mes vista, también para picos. Su utilidad operacional se evaluará con umbrales y costes."],
    ["H1 positiva, H2 no", "Mejoran el nivel medio, pero no anticipan picos: utilidad limitada para disparadores."],
    ["H1 nula o negativa", "Con la información disponible en tiempo real, no mejoran a la historia. Se reporta tal cual; no se reajusta el modelo."],
    ["V2 y V3 no coinciden", "V3 tiene poca potencia (12 meses); se reporta la discrepancia y su relación con El Niño de 2026."]],
    size=11, row_h=0.98)
siglas(s, "CIF, Clasificación Integrada de las Fases de la Seguridad Alimentaria (IPC); FEWS NET, Famine Early Warning Systems Network; H1, H2, hipótesis; V2 y V3, periodos de evaluación.")
notes(s, [
    "[50:30 – 51:30]",
    "Por último, el protocolo fija análisis de sensibilidad y cómo se interpretará cada resultado.",
    "Las sensibilidades son descriptivas, no confirmatorias: quitar cada familia de predictores; suponer una latencia de tres meses en lugar de dos; cambiar el umbral de detección y el conjunto de distritos; usar la clasificación oficial de la CIF en lugar de la de FEWS NET; asignar de otra forma el distrito de Badhan, que no tiene polígono propio en los límites oficiales; y anotar las activaciones de acción anticipatoria.",
    "A la derecha, la interpretación de cada resultado posible, escrita antes de verlo. Si las dos hipótesis se cumplen, los predictores añaden capacidad, también para los picos, y habrá que evaluar su utilidad con umbrales y costes. Si solo se cumple la primera, mejoran el nivel medio pero no anticipan picos, lo que limita su uso para disparadores.",
    "Si la primera es nula o negativa, la conclusión es que, con la información disponible en tiempo real y este instrumento de medición, los predictores no mejoran a la historia. Se reporta tal cual y no se reajusta el modelo.",
    "Y si el periodo de prueba y el prospectivo no coinciden, se reporta la discrepancia, teniendo en cuenta que el prospectivo tiene solo doce meses y cae en un año de El Niño.",
])

# =====================================================================================================  06 DECISIONS
d = divider("06", "Decisiones y próximos pasos", "Lo que necesito de la dirección hoy")
notes(d, ["[51:30]", "Termino con lo que les pido."])

s = content("Decisiones que les solicito hoy")
table(s, 0.89, 1.45, [7.4, 2.35, 1.8], [
    ["Decisión", "Quién", "Estado"],
    ["Visto bueno al ADR-0001: qué se predice", "Dirección", "Pendiente"],
    ["Visto bueno al ADR-0002: regla de ceros y 52 distritos", "Dirección", "Pendiente"],
    ["Visto bueno al ADR-0003: momento, horizonte, periodos, referencias y métricas", "Dirección", "Pendiente"],
    ["Visto bueno al ADR-0004: predictores y modelos", "Dirección", "Pendiente"],
    ["Visto bueno al pre-registro, incluidas las cuatro decisiones de construcción", "Dirección", "Pendiente"],
    ["Revista indexada en el JCR para el artículo P1 (medición)", "Dirección y doctorando", "Pendiente"],
    ["Dos congresos internacionales", "Dirección y doctorando", "Pendiente"],
    ["Congelar el pre-registro con fecha y etiqueta en el repositorio", "Doctorando", "Tras esta reunión"]],
    size=11.5, row_h=0.47,
    colors={(r, 2): ORANGE for r in range(1, 8)} | {(8, 2): TEAL})
text(s, 0.89, 5.95, 11.55, 0.4, [{"t": "Requisitos del programa (Documento de Actividades del Doctorando, situación de octubre): artículo JCR, 0 de 300 horas; congresos, 0 de 100; formación, 469 de 600.", "size": 11.5, "color": GRAY}])
siglas(s, "ADR, registro de decisión; JCR, Journal Citation Reports; P1, primer artículo.")
notes(s, [
    "[51:30 – 53:30]",
    "Estas son las decisiones que les pido.",
    "Las cinco primeras son vistos buenos: a los cuatro registros de decisión que acabamos de ver y al pre-registro, incluidas las cuatro decisiones de construcción. Si tienen observaciones a cualquiera, las incorporo antes de congelar, y así no tendré que registrarlas como desviaciones después.",
    "Las dos siguientes son requisitos del programa. Necesito elegir con ustedes una revista indexada en el Journal Citation Reports para el primer artículo, el de medición, y dos congresos internacionales. Según el Documento de Actividades del Doctorando, en octubre tenía cero de trescientas horas en el artículo, cero de cien en congresos y 469 de 600 en formación.",
    "La última es mía: congelar el pre-registro con fecha y una etiqueta en el repositorio, en cuanto incorpore sus observaciones.",
])

s = content("Próximos pasos")
nxt = [("Congelar el pre-registro", "Incorporar sus observaciones, congelar con fecha y etiqueta. Desde ahí, todo cambio es una desviación registrada."),
       ("D5 · Ajustar los modelos en V1", "Unir el desplazamiento a la tabla de predictores, evaluar los 75 candidatos en 2020–2023 y elegir una especificación."),
       ("D6 · Evaluación confirmatoria en V2", "Evaluar esa especificación en 2024–2026, una sola vez, y reportar el resultado con sus intervalos."),
       ("V3 · Réplica prospectiva", "Descargar los datos de la red el día 1 de cada mes desde septiembre de 2026; evaluar con al menos 12 meses."),
       ("En paralelo · Artículo P1", "Medición: qué miden la red de ACNUR y la matriz de la OIM, cobertura, ceros y revisiones.")]
for i, (a, b) in enumerate(nxt):
    y = 1.45 + i * 0.95
    rect(s, 0.89, y, 11.55, 0.85, fill=WHITE if i % 2 else PALE, radius=0.08)
    number(s, 1.05, y + 0.21, i + 1)
    text(s, 1.7, y, 3.9, 0.85, [{"t": a, "bold": True, "color": NAVY, "size": 13.5}], anchor="m", line=1.0)
    text(s, 5.7, y, 6.55, 0.85, [{"t": b, "size": 12, "color": DARK}], anchor="m", line=1.0)
siglas(s, "D5 y D6, pasos 5 y 6 del desarrollo; V1, V2 y V3, periodos de evaluación; P1, primer artículo; ACNUR, Alto Comisionado de las Naciones Unidas para los Refugiados; OIM, Organización Internacional para las Migraciones.")
notes(s, [
    "[53:30 – 55:00]",
    "Y los próximos pasos, en orden.",
    "Primero, incorporar sus observaciones y congelar el pre-registro.",
    "Después, el paso D5: unir por primera vez el desplazamiento a la tabla de predictores, evaluar los 75 candidatos en el periodo de desarrollo, de 2020 a 2023, y elegir una sola especificación.",
    "Luego, el paso D6: evaluar esa especificación en el periodo de prueba, de 2024 a 2026, una sola vez, y reportar el resultado con sus intervalos, sea cual sea.",
    "En paralelo sigue la réplica prospectiva: descargo los datos de la red el primer día de cada mes desde septiembre de 2026, y cuando tenga al menos doce meses evaluables los usaré para replicar.",
    "Y también en paralelo, el primer artículo, sobre la medición: qué miden la red de ACNUR y la matriz de la OIM, su cobertura, el problema de los ceros y las revisiones.",
    "Un riesgo que quiero mencionar: el trabajo de ACNUR con el instituto luxemburgués usa el mismo dato. Por eso conviene avanzar con el primer artículo cuanto antes.",
])

s = content("Preguntas y documentos de referencia")
rect(s, 0.89, 1.45, 4.3, 4.9, fill=NAVY, line=None, radius=0.04)
text(s, 1.15, 1.6, 3.8, 1.0, [{"t": "¿Preguntas?", "bold": True, "color": MINT, "size": 34}], anchor="m")
text(s, 1.15, 2.75, 3.8, 3.4, [{"t": "Repositorio privado en GitHub:", "bold": True, "color": WHITE, "size": 12},
                               {"t": "github.com/jachicanoy/somalia-aa-displacement-thesis", "color": LMINT, "size": 11.5, "after": 12},
                               {"t": "Carpeta local del proyecto:", "bold": True, "color": WHITE, "size": 12},
                               {"t": "C:\\ULoyola_PhD_Thesis", "color": LMINT, "size": 11.5}], line=1.05)
W = "C:\\ULoyola_PhD_Thesis\\thesis\\word\\"
table(s, 5.4, 1.45, [2.45, 4.59], [
    ["Documento (Word)", "Ruta"],
    ["Informe de avances", W + "Avances_fase_desarrollo_2026-12.docx"],
    ["Pre-registro", W + "revision_direccion_2026-12\\06_PREREGISTRATION.docx"],
    ["ADR-0001 a ADR-0004", W + "revision_direccion_2026-12\\ADR-000*.docx"],
    ["Estado del arte", W + "revision_direccion_2026-12\\13_ESTADO_ARTE_2026-12.docx"],
    ["Tabla de predictores (datos)", "C:\\ULoyola_PhD_Thesis\\data\\processed\\design_matrix_asof.csv"]],
    size=10, row_h=0.7)
siglas(s, "ADR, registro de decisión.")
notes(s, [
    "[55:00 – 60:00]",
    "Con esto termino. Muchas gracias por la atención.",
    "A la derecha están las rutas de los documentos que les compartí en Word: el informe de avances, el pre-registro, los cuatro registros de decisión y el estado del arte. El repositorio es privado; si quieren acceso al código, los añado como colaboradores.",
    "Quedo atento a sus preguntas y observaciones, sobre todo a las que afecten a los registros de decisión y al pre-registro, porque son las que necesito incorporar antes de congelar.",
])

# =====================================================================================================  ANNEX
d = divider("A", "Anexo", "Glosario de siglas y códigos")
notes(d, ["Anexo de consulta: glosario de siglas y códigos usados en la presentación."])

gl1 = [["Sigla", "Significado"],
       ["ACLED", "Armed Conflict Location & Event Data: base de datos de eventos de conflicto"],
       ["ACNUR", "Alto Comisionado de las Naciones Unidas para los Refugiados (UNHCR)"],
       ["ADR", "Architecture Decision Record: registro de decisión metodológica"],
       ["CHIRPS", "Climate Hazards Group InfraRed Precipitation with Station data: lluvia por satélite y estaciones"],
       ["CIF (IPC)", "Clasificación Integrada de las Fases de la Seguridad Alimentaria"],
       ["DMI", "Dipole Mode Index: índice del dipolo del océano Índico"],
       ["DRC", "Danish Refugee Council: Consejo Danés para los Refugiados"],
       ["ERA5-Land", "Reanálisis terrestre del Centro Europeo de Previsiones Meteorológicas a Medio Plazo"],
       ["ERSSTv5", "Extended Reconstructed Sea Surface Temperature, versión 5 (temperatura del mar, NOAA)"],
       ["ETT", "Emergency Trend Tracking: seguimiento de tendencias de emergencia de la OIM"],
       ["FEWS NET", "Famine Early Warning Systems Network: red de alerta temprana contra hambrunas"],
       ["FAO", "Organización de las Naciones Unidas para la Alimentación y la Agricultura"],
       ["FSNAU", "Food Security and Nutrition Analysis Unit de la FAO en Somalia"]]
gl2 = [["Sigla", "Significado"],
       ["HDX", "Humanitarian Data Exchange: plataforma de datos de OCHA"],
       ["JCR", "Journal Citation Reports: índice de revistas con factor de impacto"],
       ["LightGBM", "Light Gradient Boosting Machine: árboles de decisión potenciados"],
       ["LIST", "Luxembourg Institute of Science and Technology"],
       ["MAE", "Mean absolute error: error absoluto medio"],
       ["MODIS", "Moderate Resolution Imaging Spectroradiometer: sensor de satélite (vegetación)"],
       ["NOAA (CPC, PSL)", "Administración Nacional Oceánica y Atmosférica de EE. UU. (Climate Prediction Center; Physical Sciences Laboratory)"],
       ["OCHA", "Oficina de Coordinación de Asuntos Humanitarios de las Naciones Unidas"],
       ["OIM", "Organización Internacional para las Migraciones (IOM)"],
       ["ONI", "Oceanic Niño Index: índice oceánico de El Niño"],
       ["PMA", "Programa Mundial de Alimentos (WFP)"],
       ["PRMN / PSMN", "Protection and Return / Protection and Solutions Monitoring Network de ACNUR"],
       ["SWALIM", "Somalia Water and Land Information Management (FAO)"]]
for gl, t in ((gl1, "Glosario de siglas (1/2)"), (gl2, "Glosario de siglas (2/2)")):
    s = content(t)
    table(s, 0.89, 1.45, [2.3, 9.25], gl, size=11, row_h=0.37)
    notes(s, ["Diapositiva de consulta; no se presenta."])

s = content("Códigos internos de la tesis")
table(s, 0.89, 1.45, [2.0, 9.55], [
    ["Código", "Significado"],
    ["B0, B1, B2, B3", "Referencias: persistencia, media estacional, media del distrito y modelo lineal con historia"],
    ["D1 a D6", "Pasos del desarrollo: código, predictores, tabla de predictores, pre-registro, ajuste y evaluación"],
    ["F1 a F4", "Familias de predictores: clima observado, índices oceánicos, conflicto y vulnerabilidad"],
    ["H1, H2", "Hipótesis: mejora del error frente a B3; mejor anticipación de picos frente a B2"],
    ["h", "Horizonte: meses desde el último dato conocido (h = 2, el mes siguiente al de la predicción)"],
    ["M1, M2, M3", "Modelos: lineal, jerárquico por sistema de vida y LightGBM"],
    ["P1, P2", "Artículos: medición (P1) y predicción (P2)"],
    ["R0, R1, R2", "Reglas para meses sin registro; R2 (cero si la exposición de detección es ≥ 0,8) es la elegida"],
    ["S1, S2, S3", "Conjuntos de distritos: 76, 52 (principal) y 32"],
    ["t", "Mes en el que se hace la predicción (el día 1)"],
    ["V1, V2, V3", "Periodos: desarrollo (2020–2023), confirmatorio (2024–ago 2026) y prospectivo (desde sep 2026)"]],
    size=11, row_h=0.37)
notes(s, ["Diapositiva de consulta; no se presenta."])

prs.save(OUT)
print("saved", len(prs.slides), "slides")
