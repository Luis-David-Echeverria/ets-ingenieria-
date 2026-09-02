"""Genera el documento tecnico del proyecto en formato .docx.

Uso: python gen_documento.py
Produce ../docs/Documentacion.docx con portada, indice, secciones y los
diagramas insertados. Usa el color guinda institucional del IPN.
"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor, Inches

from md_a_docx import agregar_markdown

DOCS = Path(__file__).resolve().parent.parent / "docs"
IMG = DOCS / "imagenes"

# Guinda institucional del IPN
GUINDA = RGBColor(0x7B, 0x2C, 0x3B)
GRIS = RGBColor(0x44, 0x44, 0x44)


def titulo(doc, texto, nivel=1):
    """Agregar un encabezado con el color guinda."""
    h = doc.add_heading(level=nivel)
    run = h.add_run(texto)
    run.font.color.rgb = GUINDA
    return h


def parrafo(doc, texto, italic=False):
    p = doc.add_paragraph()
    run = p.add_run(texto)
    run.italic = italic
    return p


def tabla(doc, encabezados, filas):
    """Crear una tabla con estilo y encabezado guinda."""
    t = doc.add_table(rows=1, cols=len(encabezados))
    t.style = "Light Grid Accent 1"
    hdr = t.rows[0].cells
    for i, texto in enumerate(encabezados):
        hdr[i].paragraphs[0].add_run(texto).bold = True
    for fila in filas:
        celdas = t.add_row().cells
        for i, valor in enumerate(fila):
            celdas[i].text = str(valor)
    doc.add_paragraph()
    return t


def imagen(doc, nombre, ancho=6.0, pie=None):
    """Insertar una imagen centrada con pie opcional."""
    ruta = IMG / nombre
    if ruta.exists():
        doc.add_picture(str(ruta), width=Inches(ancho))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if pie:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(pie)
            run.italic = True
            run.font.size = Pt(9)
            run.font.color.rgb = GRIS
    doc.add_paragraph()


def portada(doc):
    for _ in range(3):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("INSTITUTO POLITÉCNICO NACIONAL")
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = GUINDA

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Escuela Superior de Cómputo")
    run.font.size = Pt(13)
    run.font.color.rgb = GUINDA

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Ingeniería en Inteligencia Artificial")
    run.font.size = Pt(12)

    for _ in range(4):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("ETS Especial")
    run.bold = True
    run.font.size = Pt(22)
    run.font.color.rgb = GUINDA

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Sistema de clasificación de especies de animales para niños")
    run.italic = True
    run.font.size = Pt(13)

    for _ in range(6):
        doc.add_paragraph()

    datos = [
        ("Alumno", "Luis David Echeverría Pérez"),
        ("Boleta", "2022630724"),
        ("Materia", "Ingeniería de Software para Sistemas Inteligentes"),
        ("Profesora", "Idalia Maldonado Castillo"),
        ("Evaluación", "Examen a Título de Suficiencia (ETS)"),
    ]
    for etiqueta, valor in datos:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"{etiqueta}: ")
        run.bold = True
        p.add_run(valor)

    doc.add_page_break()


def seccion_indice(doc):
    titulo(doc, "Índice", 1)
    secciones = [
        "1. Alcance del proyecto",
        "2. Objetivos",
        "3. Análisis de Requerimientos",
        "4. Reglas de Negocio",
        "5. Diagrama de Clases",
        "6. Casos de Uso: diagrama y trayectorias",
        "7. Diagramas de Secuencia",
        "8. Máquina de Estados",
        "9. Arquitectura del Sistema",
        "10. Evaluación del Modelo (Métricas)",
        "11. Plan de Pruebas y Pruebas de Aceptación",
        "12. Accesibilidad (WCAG 2.1)",
        "13. Usabilidad (ISO 9241-11, Nielsen y SUS)",
    ]
    for s in secciones:
        doc.add_paragraph(s, style="List Bullet")
    doc.add_page_break()


def seccion_alcance(doc):
    titulo(doc, "1. Alcance del proyecto", 1)
    parrafo(doc,
        "El presente proyecto consiste en un sistema web educativo capaz de "
        "identificar automáticamente especies de animales a partir de imágenes, "
        "utilizando técnicas de procesamiento de imágenes y aprendizaje profundo. "
        "El sistema está dirigido a niños de primaria y a sus profesores, con el "
        "propósito de que los niños aprendan a distinguir entre distintas especies "
        "de animales de una manera lúdica e interactiva.")

    titulo(doc, "Incluye", 2)
    incluye = [
        "Clasificación de al menos 10 especies de animales mediante un modelo de "
        "aprendizaje profundo (transfer learning con MobileNetV2).",
        "Interfaz gráfica amigable con estética de cuento infantil.",
        "Módulo de identificación: el niño sube una foto y recibe la predicción "
        "de la especie, que se reproduce en voz alta.",
        "Módulo de quiz: el sistema muestra un animal y el niño adivina su nombre "
        "en opción múltiple, con retroalimentación inmediata.",
        "Preprocesamiento automático de imágenes (redimensionamiento y normalización).",
        "Validaciones de entrada tanto en el cliente como en el servidor.",
        "Evaluación del modelo con métricas de clasificación (precisión, "
        "sensibilidad y especificidad).",
    ]
    for i in incluye:
        doc.add_paragraph(i, style="List Bullet")

    titulo(doc, "No incluye", 2)
    no_incluye = [
        "Registro de usuarios ni autenticación (login).",
        "Persistencia del progreso del niño a largo plazo (base de datos).",
        "Aplicación móvil nativa (el sistema es web).",
        "Reconocimiento de especies fuera de las 10 entrenadas.",
        "Detección de múltiples animales en una misma imagen.",
    ]
    for i in no_incluye:
        doc.add_paragraph(i, style="List Bullet")
    doc.add_page_break()


def seccion_objetivos(doc):
    titulo(doc, "2. Objetivos", 1)
    titulo(doc, "Objetivo general", 2)
    parrafo(doc,
        "Desarrollar un sistema inteligente que clasifique automáticamente al menos "
        "10 especies de animales a partir de imágenes, con una interfaz amigable "
        "para niños de primaria, alcanzando una buena eficiencia y capacidad de "
        "generalización del modelo.")
    titulo(doc, "Objetivos particulares", 2)
    objs = [
        "Entrenar un clasificador mediante transfer learning con una precisión "
        "superior al 85% en el conjunto de prueba.",
        "Preprocesar las imágenes (redimensionar a 224x224 y normalizar) para "
        "homogeneizar la entrada al modelo.",
        "Exponer el modelo a través de una API REST (FastAPI).",
        "Construir una interfaz interactiva con un modo de identificación y un "
        "modo de quiz.",
        "Reproducir en voz alta el nombre de la especie para reforzar el aprendizaje.",
        "Evaluar el modelo con métricas de precisión, sensibilidad y especificidad.",
    ]
    for o in objs:
        doc.add_paragraph(o, style="List Bullet")
    doc.add_page_break()


def seccion_requerimientos(doc):
    titulo(doc, "3. Análisis de Requerimientos", 1)
    titulo(doc, "Requerimientos funcionales", 2)
    tabla(doc, ["Requerimiento"], [
        ["Cargar una imagen y clasificar la especie del animal"],
        ["Devolver la especie predicha junto con su nivel de confianza"],
        ["Reproducir el nombre de la especie en voz alta"],
        ["Mostrar un animal aleatorio en el modo quiz"],
        ["Presentar opción múltiple con tres nombres de especie"],
        ["Validar la respuesta del quiz e indicar si es correcta"],
        ["Preprocesar la imagen: redimensionar y normalizar"],
        ["Mostrar el puntaje final del quiz en estrellas"],
        ["Navegar el libro con controles visibles y con el teclado"],
    ])
    titulo(doc, "Requerimientos no funcionales", 2)
    tabla(doc, ["Requerimiento"], [
        ["Interfaz amigable e intuitiva para niños de primaria"],
        ["Tiempo de predicción menor a 3 segundos"],
        ["Exactitud del modelo mayor o igual a 85 %"],
        ["Ejecutable en local, frontend y backend"],
        ["El modelo debe generalizar y evitar el sobreajuste"],
        ["Validación de entradas en cliente y servidor"],
        ["La interfaz debe cumplir WCAG 2.1 nivel AA"],
    ])
    doc.add_page_break()


def seccion_reglas(doc):
    titulo(doc, "4. Reglas de Negocio", 1)
    tabla(doc, ["Regla", "Descripción"], [
        ["Umbral de reconocimiento",
         "El sistema solo reconoce las 10 especies entrenadas; si la confianza "
         "es menor a 85 %, informa que no pudo reconocer al animal."],
        ["La respuesta correcta siempre se ofrece",
         "El quiz incluye siempre el nombre correcto entre las tres opciones."],
        ["Distractores de otras especies",
         "Las dos opciones restantes se eligen aleatoriamente entre las demás "
         "especies del catálogo."],
        ["Sin especies repetidas en una ronda",
         "La regla se aplica en el servidor mediante muestreo sin reemplazo, "
         "no en la interfaz."],
        ["Solo imágenes válidas",
         "Se aceptan únicamente archivos de imagen legibles y de hasta 10 MB."],
        ["La respuesta no viaja al navegador",
         "El servidor la guarda y la valida cuando el niño contesta."],
        ["Fotografías reales en el quiz",
         "Las imágenes provienen del dataset y se seleccionan automáticamente "
         "entre las que el modelo clasifica con mayor confianza."],
    ])
    doc.add_page_break()


def seccion_diagramas(doc):
    """Diagramas UML, cada uno con su imagen y la documentacion que lo acompana."""
    titulo(doc, "5. Diagrama de Clases", 1)
    parrafo(doc,
        "Representa las clases y servicios principales del backend y los servicios "
        "del modelo de inteligencia artificial.")
    imagen(doc, "clases.png", 6.0, "Figura 1. Diagrama de clases")
    agregar_markdown(doc, DOCS / "01-diagrama-clases.md", desplazamiento=1, omitir_titulo=True)
    doc.add_page_break()

    titulo(doc, "6. Casos de Uso: diagrama y trayectorias", 1)
    imagen(doc, "casos-de-uso.png", 6.5, "Figura 2. Diagrama de casos de uso")
    agregar_markdown(doc, DOCS / "02-casos-de-uso.md", desplazamiento=1, omitir_titulo=True)
    doc.add_page_break()

    titulo(doc, "7. Diagramas de Secuencia", 1)
    parrafo(doc, "Flujo de la identificación de un animal por foto:")
    imagen(doc, "secuencia-identificar.png", 4.5, "Figura 3. Secuencia: identificar animal")
    parrafo(doc, "Flujo de una pregunta del quiz:")
    imagen(doc, "secuencia-quiz.png", 4.5, "Figura 4. Secuencia: responder quiz")
    agregar_markdown(doc, DOCS / "03-diagramas-secuencia.md", desplazamiento=1, omitir_titulo=True)
    doc.add_page_break()

    titulo(doc, "8. Máquina de Estados", 1)
    parrafo(doc, "Estados de navegación del libro (recorrido del cuento):")
    imagen(doc, "maquina-estados-libro.png", 6.5, "Figura 5. Máquina de estados del libro")
    parrafo(doc, "Estados de una pregunta del quiz:")
    imagen(doc, "maquina-estados-quiz.png", 6.0, "Figura 6. Máquina de estados del quiz")
    agregar_markdown(doc, DOCS / "04-maquina-estados.md", desplazamiento=1, omitir_titulo=True)
    doc.add_page_break()

    titulo(doc, "9. Arquitectura del Sistema", 1)
    parrafo(doc,
        "El sistema sigue una arquitectura cliente-servidor de tres capas: un "
        "frontend en React que consume una API REST en FastAPI, la cual utiliza "
        "el modelo MobileNetV2 entrenado mediante transfer learning.")
    imagen(doc, "arquitectura.png", 5.5, "Figura 7. Arquitectura general")
    doc.add_page_break()


def seccion_pantallas(doc):
    """Insertar las capturas de todas las pantallas del sistema."""
    titulo(doc, "Pantallas del sistema", 2)
    parrafo(doc,
        "Capturas generadas automáticamente recorriendo la aplicación real con "
        "un navegador controlado, de modo que siempre corresponden a la versión "
        "vigente del sistema.")

    pantallas = [
        ("portada.png", "Figura 8. Portada y barra de navegación"),
        ("identificar.png", "Figura 9. Identificar: estado inicial"),
        ("identificar-foco-teclado.png", "Figura 10. Foco visible al navegar con teclado"),
        ("identificado.png", "Figura 11. Animal reconocido, con su porcentaje de seguridad"),
        ("no-identificado.png", "Figura 12. Confianza bajo el umbral: no se reconoce"),
        ("quiz-neutral.png", "Figura 13. Pregunta del quiz con foto real, sin responder"),
        ("quiz-correcto.png", "Figura 14. Respuesta correcta: color y etiqueta de texto"),
        ("quiz-incorrecto.png", "Figura 15. Respuesta incorrecta: se revela la correcta"),
        ("contraportada.png", "Figura 16. Contraportada con el puntaje y los créditos"),
    ]
    for archivo, pie in pantallas:
        ruta = IMG / "pantallas" / archivo
        if ruta.exists():
            doc.add_picture(str(ruta), width=Inches(5.8))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(pie)
            run.italic = True
            run.font.size = Pt(9)
            run.font.color.rgb = GRIS
    doc.add_page_break()


def main():
    doc = Document()
    # Fuente base
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    portada(doc)
    seccion_indice(doc)
    seccion_alcance(doc)
    seccion_objetivos(doc)
    seccion_requerimientos(doc)
    seccion_reglas(doc)
    seccion_diagramas(doc)
    seccion_pantallas(doc)

    # Las secciones siguientes se arman leyendo los documentos de docs/,
    # para que el Word y la documentacion tecnica nunca se desincronicen
    titulo(doc, "10. Evaluación del Modelo (Métricas)", 1)
    agregar_markdown(doc, DOCS / "metricas.md", desplazamiento=1, omitir_titulo=True)
    doc.add_page_break()

    titulo(doc, "11. Plan de Pruebas y Pruebas de Aceptación", 1)
    agregar_markdown(doc, DOCS / "05-pruebas-aceptacion.md", desplazamiento=1, omitir_titulo=True)
    doc.add_page_break()

    titulo(doc, "12. Accesibilidad (WCAG 2.1)", 1)
    agregar_markdown(doc, DOCS / "06-accesibilidad.md", desplazamiento=1, omitir_titulo=True)
    doc.add_page_break()

    titulo(doc, "13. Usabilidad (ISO 9241-11, Nielsen y SUS)", 1)
    agregar_markdown(doc, DOCS / "07-usabilidad.md", desplazamiento=1, omitir_titulo=True)

    salida = DOCS / "Documentacion.docx"
    doc.save(salida)
    print("Documento generado en", salida)


if __name__ == "__main__":
    main()
