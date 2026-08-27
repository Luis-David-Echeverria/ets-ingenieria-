"""Conversion de los documentos Markdown del proyecto a contenido de Word.

Permite que Documentacion.docx se arme leyendo los mismos archivos .md que
viven en docs/, de modo que el documento entregado y la documentacion tecnica
nunca queden desincronizados.

Soporta: encabezados, parrafos con negritas/cursivas/codigo, tablas, listas,
citas, bloques de codigo e imagenes. Los bloques de mermaid se omiten, porque
sus diagramas ya estan renderizados como PNG.
"""

import re

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

GUINDA = RGBColor(0x7B, 0x2C, 0x3B)
GRIS = RGBColor(0x44, 0x44, 0x44)

# Fragmentos con formato: negrita, cursiva, codigo y enlaces
PATRON_FORMATO = re.compile(
    r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|(?<![\*\w])\*[^*\s][^*]*?\*(?!\w))"
)


def _escribir_fragmentos(parrafo, texto):
    """Agregar el texto a un parrafo respetando el formato en linea."""
    for parte in PATRON_FORMATO.split(texto):
        if not parte:
            continue
        if parte.startswith("**") and parte.endswith("**"):
            parrafo.add_run(parte[2:-2]).bold = True
        elif parte.startswith("`") and parte.endswith("`"):
            run = parrafo.add_run(parte[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
        elif parte.startswith("[") and "](" in parte:
            # De un enlace solo interesa el texto visible
            parrafo.add_run(parte[1:parte.index("](")])
        elif parte.startswith("*") and parte.endswith("*"):
            parrafo.add_run(parte[1:-1]).italic = True
        else:
            parrafo.add_run(parte)


def _limpiar_celda(texto):
    """Quitar las marcas de formato dentro de una celda de tabla."""
    texto = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", texto)
    texto = texto.replace("**", "").replace("`", "")
    return texto.strip()


def _tabla(doc, lineas):
    """Construir una tabla de Word a partir de las lineas de una tabla Markdown."""
    filas = []
    for linea in lineas:
        celdas = [c for c in linea.strip().strip("|").split("|")]
        # La linea de guiones solo separa el encabezado
        if all(set(c.strip()) <= set("-: ") for c in celdas):
            continue
        filas.append([_limpiar_celda(c) for c in celdas])

    if not filas:
        return

    ancho = max(len(f) for f in filas)
    tabla = doc.add_table(rows=1, cols=ancho)
    tabla.style = "Light Grid Accent 1"

    encabezado = tabla.rows[0].cells
    for i, texto in enumerate(filas[0][:ancho]):
        encabezado[i].paragraphs[0].add_run(texto).bold = True

    for fila in filas[1:]:
        celdas = tabla.add_row().cells
        for i, valor in enumerate(fila[:ancho]):
            celdas[i].text = valor

    doc.add_paragraph()


def _imagen(doc, ruta, pie=None, ancho=6.0):
    """Insertar una imagen centrada con pie de figura."""
    if not ruta.exists():
        return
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


def agregar_markdown(doc, ruta_md, desplazamiento=0, omitir_titulo=False):
    """Volcar un archivo Markdown dentro del documento de Word.

    desplazamiento desplaza los niveles de encabezado (util para anidar un
    documento como subseccion de otro). omitir_titulo descarta el encabezado
    de primer nivel, cuando la seccion ya lo aporta.
    """
    lineas = ruta_md.read_text(encoding="utf-8").split("\n")
    base = ruta_md.parent
    i = 0
    primer_titulo_visto = False

    while i < len(lineas):
        linea = lineas[i]
        despojada = linea.strip()

        # Bloques de codigo
        if despojada.startswith("```"):
            lenguaje = despojada[3:].strip().lower()
            i += 1
            cuerpo = []
            while i < len(lineas) and not lineas[i].strip().startswith("```"):
                cuerpo.append(lineas[i])
                i += 1
            i += 1
            # Los diagramas de mermaid ya estan renderizados como imagen
            if lenguaje != "mermaid" and cuerpo:
                p = doc.add_paragraph()
                run = p.add_run("\n".join(cuerpo))
                run.font.name = "Consolas"
                run.font.size = Pt(9)
                run.font.color.rgb = GRIS
            continue

        # Tablas
        if despojada.startswith("|"):
            bloque = []
            while i < len(lineas) and lineas[i].strip().startswith("|"):
                bloque.append(lineas[i])
                i += 1
            _tabla(doc, bloque)
            continue

        # Imagenes
        coincidencia = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", despojada)
        if coincidencia:
            pie, destino = coincidencia.group(1), coincidencia.group(2)
            _imagen(doc, (base / destino).resolve(), pie=pie)
            i += 1
            continue

        # Encabezados
        coincidencia = re.match(r"(#{1,6})\s+(.*)", despojada)
        if coincidencia:
            nivel = len(coincidencia.group(1))
            texto = coincidencia.group(2).strip()
            i += 1
            if nivel == 1:
                if omitir_titulo and not primer_titulo_visto:
                    primer_titulo_visto = True
                    continue
                primer_titulo_visto = True
            encabezado = doc.add_heading(level=min(nivel + desplazamiento, 9))
            run = encabezado.add_run(re.sub(r"[`*]", "", texto))
            run.font.color.rgb = GUINDA
            continue

        # Separadores horizontales
        if despojada in {"---", "***", "___"}:
            i += 1
            continue

        # Listas
        coincidencia = re.match(r"[-*+]\s+(.*)", despojada)
        if coincidencia:
            p = doc.add_paragraph(style="List Bullet")
            _escribir_fragmentos(p, coincidencia.group(1))
            i += 1
            continue

        coincidencia = re.match(r"\d+\.\s+(.*)", despojada)
        if coincidencia:
            p = doc.add_paragraph(style="List Number")
            _escribir_fragmentos(p, coincidencia.group(1))
            i += 1
            continue

        # Citas
        if despojada.startswith(">"):
            bloque = []
            while i < len(lineas) and lineas[i].strip().startswith(">"):
                bloque.append(lineas[i].strip().lstrip(">").strip())
                i += 1
            p = doc.add_paragraph()
            run = p.add_run(" ".join(bloque))
            run.italic = True
            run.font.color.rgb = GRIS
            continue

        # Linea en blanco
        if not despojada:
            i += 1
            continue

        # Parrafo: unir las lineas seguidas hasta el siguiente bloque
        bloque = []
        while i < len(lineas):
            actual = lineas[i].strip()
            if not actual or re.match(r"(#{1,6}\s|[-*+]\s|\d+\.\s|\||>|```|!\[)", actual):
                break
            if actual in {"---", "***", "___"}:
                break
            bloque.append(actual)
            i += 1
        p = doc.add_paragraph()
        _escribir_fragmentos(p, " ".join(bloque))
