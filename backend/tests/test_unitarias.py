"""Pruebas unitarias: cada modulo del backend probado de forma aislada.

Nivel de prueba: UNITARIO (caja blanca sobre services/).
"""

import io

import pytest
import torch
from PIL import Image

from services import preprocess, quiz, species

pytestmark = pytest.mark.unitaria


# --- services/preprocess.py -------------------------------------------------

def test_preprocess_devuelve_tensor_con_dimension_de_lote(imagen_png):
    """El preprocesamiento debe entregar un tensor 1x3x224x224 listo para el modelo."""
    tensor = preprocess.prepare_image(imagen_png)
    assert isinstance(tensor, torch.Tensor)
    assert tensor.shape == (1, 3, 224, 224)


def test_preprocess_homogeneiza_cualquier_resolucion():
    """Imagenes de distinto tamano deben salir todas al mismo tamano (redimensionamiento)."""
    formas = set()
    for ancho, alto in [(50, 300), (1024, 768), (224, 224)]:
        buffer = io.BytesIO()
        Image.new("RGB", (ancho, alto), (10, 20, 30)).save(buffer, "PNG")
        formas.add(tuple(preprocess.prepare_image(buffer.getvalue()).shape))
    assert formas == {(1, 3, 224, 224)}


def test_preprocess_convierte_escala_de_grises_a_tres_canales():
    """Una imagen en escala de grises debe convertirse a RGB antes de normalizar."""
    buffer = io.BytesIO()
    Image.new("L", (100, 100), 128).save(buffer, "PNG")
    tensor = preprocess.prepare_image(buffer.getvalue())
    assert tensor.shape[1] == 3


def test_preprocess_descarta_el_canal_alfa():
    """Un PNG con transparencia debe quedar en 3 canales."""
    buffer = io.BytesIO()
    Image.new("RGBA", (100, 100), (200, 100, 50, 128)).save(buffer, "PNG")
    assert preprocess.prepare_image(buffer.getvalue()).shape[1] == 3


def test_preprocess_normaliza_fuera_del_rango_cero_uno():
    """Tras normalizar con la media/desviacion de ImageNet los valores salen del rango [0,1]."""
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), (255, 255, 255)).save(buffer, "PNG")
    tensor = preprocess.prepare_image(buffer.getvalue())
    assert tensor.max() > 1.0


# --- services/species.py ----------------------------------------------------

def test_catalogo_tiene_al_menos_diez_especies():
    """El PDF exige reconocer al menos 10 especies distintas."""
    assert len(species.SPECIES) >= 10


def test_los_identificadores_de_especie_son_unicos():
    """No debe haber ids duplicados en el catalogo."""
    ids = [s["id"] for s in species.SPECIES]
    assert len(ids) == len(set(ids))


def test_cada_especie_tiene_los_campos_que_consume_la_interfaz():
    """Toda especie necesita id, nombre, icono y articulo gramatical."""
    for s in species.SPECIES:
        assert {"id", "name", "icon", "article"} <= set(s)


def test_el_mapeo_de_carpetas_cubre_todas_las_especies():
    """Cada carpeta del dataset (en italiano) debe mapear a una especie del catalogo."""
    assert set(species.FOLDER_TO_ID.values()) == {s["id"] for s in species.SPECIES}


def test_get_species_devuelve_none_ante_id_desconocido():
    """Un id inexistente no debe reventar, debe devolver None."""
    assert species.get_species("dinosaurio") is None


# --- services/quiz.py -------------------------------------------------------

def test_el_banco_de_imagenes_esta_disponible():
    """El quiz necesita imagenes reales curadas del dataset."""
    assert quiz.has_images()


def test_cada_especie_del_quiz_tiene_imagenes_reales():
    """Toda especie elegible debe tener al menos una foto en el banco."""
    for especie in quiz.available_species():
        assert len(quiz.IMAGE_INDEX[especie["id"]]) > 0


def test_la_ronda_trae_el_numero_de_preguntas_configurado():
    """Una ronda debe traer ROUND_SIZE preguntas."""
    ronda = quiz.make_round()
    assert len(ronda["questions"]) == quiz.ROUND_SIZE


def test_cada_pregunta_ofrece_tres_opciones():
    """Opcion multiple de 3 nombres, como pide el enunciado."""
    for pregunta in quiz.make_round()["questions"]:
        assert len(pregunta["options"]) == quiz.OPTIONS_PER_QUESTION


def test_las_opciones_de_una_pregunta_no_se_repiten():
    """Los tres nombres ofrecidos deben ser distintos entre si."""
    for pregunta in quiz.make_round()["questions"]:
        ids = [o["id"] for o in pregunta["options"]]
        assert len(ids) == len(set(ids))


def test_check_answer_rechaza_una_ronda_inexistente():
    """Una ronda desconocida debe devolver None, no una respuesta inventada."""
    assert quiz.check_answer("ronda-falsa", "pregunta-falsa", "perro") is None
