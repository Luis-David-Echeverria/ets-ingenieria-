"""Verificacion de las reglas de negocio declaradas en la documentacion.

RN-01: si la confianza es menor a 0.85 el sistema informa que no reconocio al animal.
RN-02: el quiz siempre incluye la respuesta correcta entre las 3 opciones.
RN-03: los distractores se eligen entre las demas especies.
RN-04: dentro de una ronda ninguna especie se repite.

Las reglas se verifican por muestreo repetido, no con una sola ejecucion, porque
la generacion de preguntas es aleatoria.
"""

import pytest

from conftest import subir
from services import quiz

pytestmark = pytest.mark.negocio

# Repeticiones para dar evidencia estadistica sobre un generador aleatorio
REPETICIONES = 200

# Umbral de confianza declarado en RN-01 (frontend/src/config.js)
UMBRAL_CONFIANZA = 0.85


# --- RN-01 ------------------------------------------------------------------

@pytest.mark.modelo
def test_rn01_las_imagenes_del_banco_superan_el_umbral(client):
    """RN-01: el umbral de 0.85 debe dejar pasar animales claramente reconocibles.

    Tabla de decision:
        confianza >= 0.85  ->  se anuncia la especie y se dice en voz alta
        confianza <  0.85  ->  se muestra "No pude reconocer al animal"
    """
    bajo_umbral = []
    for especie in quiz.available_species():
        archivo = quiz.IMAGE_INDEX[especie["id"]][0]
        ruta = quiz.IMAGES_DIR / especie["id"] / archivo
        cuerpo = subir(client, ruta.read_bytes()).json()
        if cuerpo["confidence"] < UMBRAL_CONFIANZA:
            bajo_umbral.append((especie["id"], cuerpo["confidence"]))
    assert not bajo_umbral, f"Especies por debajo del umbral: {bajo_umbral}"


@pytest.mark.modelo
def test_rn01_la_confianza_siempre_es_una_probabilidad_valida(client, foto_perro):
    """La confianza reportada debe ser una probabilidad en el rango [0, 1]."""
    confianza = subir(client, foto_perro).json()["confidence"]
    assert 0.0 <= confianza <= 1.0


@pytest.mark.modelo
def test_rn01_una_imagen_sin_animal_no_deberia_superar_el_umbral(client):
    """Una imagen de ruido no representa ninguna especie: no deberia darse por reconocida."""
    import io
    import random

    from PIL import Image

    rng = random.Random(7)
    imagen = Image.new("RGB", (224, 224))
    imagen.putdata([(rng.randrange(256), rng.randrange(256), rng.randrange(256))
                    for _ in range(224 * 224)])
    buffer = io.BytesIO()
    imagen.save(buffer, "PNG")

    cuerpo = subir(client, buffer.getvalue(), nombre="ruido.png", tipo="image/png").json()
    assert cuerpo["confidence"] < UMBRAL_CONFIANZA


# --- RN-02 ------------------------------------------------------------------

def test_rn02_la_respuesta_correcta_siempre_esta_entre_las_opciones():
    """RN-02: en toda pregunta, la especie de la foto debe figurar como opcion."""
    for _ in range(REPETICIONES):
        for pregunta in quiz.make_round()["questions"]:
            correcta = pregunta["imageUrl"].split("/")[2]
            assert correcta in {o["id"] for o in pregunta["options"]}


# --- RN-03 ------------------------------------------------------------------

def test_rn03_los_distractores_son_especies_distintas_a_la_correcta():
    """RN-03: las otras dos opciones deben ser especies reales y distintas de la respuesta."""
    catalogo = {s["id"] for s in quiz.available_species()}
    for _ in range(REPETICIONES):
        for pregunta in quiz.make_round()["questions"]:
            correcta = pregunta["imageUrl"].split("/")[2]
            distractores = [o["id"] for o in pregunta["options"] if o["id"] != correcta]
            assert len(distractores) == quiz.OPTIONS_PER_QUESTION - 1
            assert set(distractores) <= catalogo


# --- RN-04 ------------------------------------------------------------------

def test_rn04_ninguna_especie_se_repite_dentro_de_una_ronda():
    """RN-04: la regla se aplica en el servidor, por muestreo sin reemplazo."""
    for _ in range(REPETICIONES):
        especies = [p["imageUrl"].split("/")[2] for p in quiz.make_round()["questions"]]
        assert len(especies) == len(set(especies))


def test_rn04_se_cumple_tambien_a_traves_de_la_api(client):
    """RN-04 verificada extremo a extremo sobre HTTP, no solo en el servicio."""
    for _ in range(30):
        ronda = client.get("/quiz/round").json()
        especies = [p["imageUrl"].split("/")[2] for p in ronda["questions"]]
        assert len(especies) == len(set(especies))


def test_rondas_distintas_generan_identificadores_distintos(client):
    """Cada ronda debe ser independiente: no puede reutilizarse el mismo identificador."""
    ids = {client.get("/quiz/round").json()["roundId"] for _ in range(20)}
    assert len(ids) == 20
