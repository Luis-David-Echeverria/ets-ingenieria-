"""Pruebas automatizadas de accesibilidad (WCAG 2.1, nivel AA).

No sustituyen la revision manual, pero verifican de forma reproducible los
criterios que si se pueden comprobar sobre el codigo fuente de la interfaz:

    1.1.1  Contenido no textual        - toda imagen informativa lleva alt
    1.4.1  Uso del color               - el resultado no se comunica solo con color
    1.4.3  Contraste minimo            - 4.5:1 en texto normal
    1.4.10 Reflujo                     - el contenido no se recorta
    2.1.1  Teclado                     - todo control es operable con teclado
    2.3.3  Animacion por interaccion   - se respeta prefers-reduced-motion
    2.4.2  Titulo de pagina            - descriptivo
    2.4.7  Foco visible                - hay indicador de foco
    2.5.5  Tamano del objetivo         - area tactil de al menos 44x44 px
    3.1.1  Idioma de la pagina         - declarado en el html
    4.1.3  Mensajes de estado          - anunciados con aria-live
"""

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.accesibilidad

FRONTEND = Path(__file__).resolve().parent.parent.parent / "frontend"
SRC = FRONTEND / "src"

# Relacion de contraste exigida por WCAG 2.1 AA para texto normal
CONTRASTE_AA = 4.5


def _leer(*partes):
    """Leer un archivo del frontend como texto."""
    return (FRONTEND / Path(*partes)).read_text(encoding="utf-8")


def _canal(valor):
    """Linealizar un canal de color segun la formula de WCAG."""
    v = valor / 255
    return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4


def luminancia(hex_color):
    """Calcular la luminancia relativa de un color hexadecimal."""
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _canal(r) + 0.7152 * _canal(g) + 0.0722 * _canal(b)


def contraste(color_a, color_b):
    """Calcular la relacion de contraste entre dos colores (formula oficial WCAG)."""
    la, lb = luminancia(color_a), luminancia(color_b)
    claro, oscuro = max(la, lb), min(la, lb)
    return (claro + 0.05) / (oscuro + 0.05)


def variables_css():
    """Extraer las variables de color declaradas en la raiz del tema."""
    css = _leer("src", "styles", "global.css")
    return dict(re.findall(r"(--[a-z-]+):\s*(#[0-9a-fA-F]{3,6});", css))


# --- 1.4.3 Contraste minimo -------------------------------------------------

def test_la_formula_de_contraste_es_correcta():
    """Verificar el calculo contra valores conocidos: negro sobre blanco es 21:1."""
    assert contraste("#000000", "#ffffff") == pytest.approx(21.0, abs=0.01)
    assert contraste("#ffffff", "#ffffff") == pytest.approx(1.0, abs=0.01)


def test_1_4_3_el_texto_del_libro_contrasta_sobre_el_papel():
    """El texto principal y el suave deben superar 4.5:1 sobre el fondo de papel."""
    v = variables_css()
    for nombre in ["--ink", "--ink-soft"]:
        ratio = contraste(v[nombre], v["--paper"])
        assert ratio >= CONTRASTE_AA, f"{nombre} da {ratio:.2f}:1 sobre el papel"


@pytest.mark.parametrize("variable", ["--secondary", "--primary", "--success", "--error"])
def test_1_4_3_los_botones_contrastan_con_su_texto_blanco(variable):
    """Todo color usado como fondo de boton debe dar 4.5:1 contra texto blanco."""
    ratio = contraste(variables_css()[variable], "#ffffff")
    assert ratio >= CONTRASTE_AA, f"{variable} da solo {ratio:.2f}:1 con texto blanco"


def test_1_4_3_los_estados_del_quiz_contrastan():
    """Los fondos de respuesta correcta e incorrecta deben cumplir AA."""
    css = _leer("src", "styles", "book.css")
    for clase in ["name-btn--correct", "name-btn--wrong"]:
        bloque = re.search(r"\." + clase + r"\s*\{(.*?)\}", css, re.S).group(1)
        color = re.search(r"background:\s*(#[0-9a-fA-F]{6})", bloque).group(1)
        ratio = contraste(color, "#ffffff")
        assert ratio >= CONTRASTE_AA, f".{clase} da solo {ratio:.2f}:1"


# --- 1.4.1 Uso del color ----------------------------------------------------

def test_1_4_1_el_resultado_del_quiz_no_depende_solo_del_color():
    """Ademas del verde y el rojo debe aparecer una etiqueta de texto en el boton."""
    jsx = _leer("src", "sheets", "QuizSheet.jsx")
    assert "name-btn__mark" in jsx
    assert "Correcta" in jsx and "Tu respuesta" in jsx


def test_1_4_1_la_seccion_actual_se_marca_sin_depender_del_color():
    """El boton de la seccion activa lleva aria-current y subrayado, no solo color."""
    assert "aria-current" in _leer("src", "components", "BookNav.jsx")
    css = _leer("src", "styles", "book.css")
    bloque = re.search(r"\.jump-btn\[aria-current=\"page\"\]\s*\{(.*?)\}", css, re.S).group(1)
    assert "text-decoration" in bloque


# --- 2.1.1 Teclado ----------------------------------------------------------

def test_2_1_1_la_zona_de_carga_es_operable_con_teclado():
    """La zona de carga debe tener rol, foco y manejo de Enter y Espacio."""
    jsx = _leer("src", "components", "ImageDropzone.jsx")
    assert "role=\"button\"" in jsx
    assert "tabIndex={0}" in jsx
    assert "onKeyDown" in jsx
    assert "Enter" in jsx


def test_2_1_1_el_libro_se_puede_pasar_con_el_teclado():
    """Las flechas izquierda y derecha deben cambiar de pagina."""
    jsx = _leer("src", "components", "Book.jsx")
    assert "ArrowRight" in jsx and "ArrowLeft" in jsx
    assert "addEventListener" in jsx


def test_2_1_1_existe_navegacion_visible_ademas_del_arrastre():
    """Debe haber botones reales de anterior y siguiente, no solo gesto de raton."""
    jsx = _leer("src", "components", "BookNav.jsx")
    assert "Página anterior" in jsx
    assert "Página siguiente" in jsx


def test_2_1_1_el_campo_de_archivo_no_duplica_el_recorrido_de_tabulacion():
    """El campo de archivo va fuera del tab: la zona completa ya es el control."""
    jsx = _leer("src", "components", "ImageDropzone.jsx")
    assert "tabIndex={-1}" in jsx and "aria-hidden=\"true\"" in jsx


# --- 2.4.7 Foco visible y 2.5.5 Tamano del objetivo -------------------------

def test_2_4_7_hay_indicador_de_foco_visible():
    """Debe existir una regla de foco visible con contorno perceptible."""
    css = _leer("src", "styles", "global.css")
    bloque = re.search(r":focus-visible\s*\{(.*?)\}", css, re.S)
    assert bloque, "no hay regla :focus-visible"
    assert "outline" in bloque.group(1)


def test_2_5_5_los_botones_de_navegacion_tienen_area_tactil_suficiente():
    """Los controles deben declarar al menos 44 px de alto, para manos pequenas."""
    css = _leer("src", "styles", "book.css")
    bloque = re.search(r"\.nav-btn,\s*\.jump-btn\s*\{(.*?)\}", css, re.S).group(1)
    alto = int(re.search(r"min-height:\s*(\d+)px", bloque).group(1))
    assert alto >= 44


# --- 1.1.1, 2.4.2, 3.1.1 y 4.1.3 -------------------------------------------

def test_3_1_1_el_idioma_esta_declarado():
    """El documento debe declarar el idioma para la voz y los lectores de pantalla."""
    assert "lang=\"es\"" in _leer("index.html")


def test_2_4_2_el_titulo_de_pagina_es_descriptivo():
    """El titulo no puede ser una sigla vacia de significado."""
    titulo = re.search(r"<title>(.*?)</title>", _leer("index.html")).group(1)
    assert len(titulo) > 10 and titulo != "ETS"


def test_1_1_1_las_imagenes_informativas_tienen_texto_alternativo():
    """Toda etiqueta de imagen del proyecto debe declarar texto alternativo."""
    faltantes = []
    for archivo in SRC.rglob("*.jsx"):
        contenido = archivo.read_text(encoding="utf-8")
        # Descartar comentarios: pueden mencionar etiquetas sin ser codigo real
        contenido = re.sub(r"//[^\n]*|/\*.*?\*/|\{/\*.*?\*/\}", "", contenido, flags=re.S)
        for etiqueta in re.findall(r"<img\s[^>]*>", contenido, re.S):
            if "alt=" not in etiqueta:
                faltantes.append(f"{archivo.name}: {etiqueta[:60]}")
    assert not faltantes, f"imagenes sin alt: {faltantes}"


def test_4_1_3_los_mensajes_de_estado_se_anuncian():
    """El resultado de identificar, del quiz y la posicion deben ser regiones vivas."""
    assert "aria-live=\"polite\"" in _leer("src", "sheets", "IdentifySheet.jsx")
    assert "aria-live=\"polite\"" in _leer("src", "sheets", "QuizSheet.jsx")
    assert "aria-live=\"polite\"" in _leer("src", "components", "BookNav.jsx")


# --- 1.4.10 Reflujo y 2.3.3 Animacion ---------------------------------------

def test_1_4_10_el_contenido_no_queda_recortado():
    """El cuerpo debe permitir desplazamiento vertical en pantallas bajas."""
    css = _leer("src", "styles", "global.css")
    cuerpo = re.search(r"\nbody\s*\{(.*?)\n\}", css, re.S).group(1)
    assert "overflow-y: auto" in cuerpo
    assert "overflow: hidden" not in cuerpo


def test_2_3_3_se_respeta_la_preferencia_de_menos_animacion():
    """Debe existir el bloque que atiende prefers-reduced-motion."""
    assert "prefers-reduced-motion" in _leer("src", "styles", "global.css")
