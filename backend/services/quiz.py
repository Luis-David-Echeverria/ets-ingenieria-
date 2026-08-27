"""Generacion y validacion de rondas del quiz.

Una ronda son N preguntas sin especie repetida (RN-04). El servidor guarda la
respuesta correcta y nunca la envia al cliente: la valida cuando el nino
contesta, de modo que la regla de negocio vive en el backend y no en la UI.
"""

import random
import uuid
from collections import OrderedDict
from pathlib import Path

from .species import SPECIES, get_species

# Banco de imagenes reales curadas desde el dataset
IMAGES_DIR = Path(__file__).resolve().parent.parent / "quiz_images"

# Preguntas por ronda y opciones de respuesta por pregunta
ROUND_SIZE = 6
OPTIONS_PER_QUESTION = 3

# Rondas activas en memoria; se descartan las mas viejas al llegar al tope
MAX_ACTIVE_ROUNDS = 200
_rounds = OrderedDict()


def _build_image_index():
    """Indexar las imagenes disponibles por especie."""
    index = {}
    for species in SPECIES:
        carpeta = IMAGES_DIR / species["id"]
        if not carpeta.is_dir():
            continue
        archivos = sorted(p.name for p in carpeta.glob("*.jpg"))
        if archivos:
            index[species["id"]] = archivos
    return index


IMAGE_INDEX = _build_image_index()


def has_images():
    """Indicar si el banco de imagenes del quiz esta disponible."""
    return len(IMAGE_INDEX) >= OPTIONS_PER_QUESTION


def available_species():
    """Especies que tienen imagenes para el quiz."""
    return [s for s in SPECIES if s["id"] in IMAGE_INDEX]


def make_round(rng=None):
    """Armar una ronda completa de preguntas sin repetir especie (RN-04)."""
    rng = rng or random
    elegibles = available_species()
    total = min(ROUND_SIZE, len(elegibles))

    # Muestreo sin reemplazo: garantiza que ninguna especie se repita
    objetivos = rng.sample(elegibles, total)

    round_id = uuid.uuid4().hex
    respuestas = {}
    preguntas = []

    for objetivo in objetivos:
        # Distractores tomados de las demas especies (RN-03)
        otras = [s for s in elegibles if s["id"] != objetivo["id"]]
        distractores = rng.sample(otras, OPTIONS_PER_QUESTION - 1)
        opciones = [objetivo, *distractores]
        rng.shuffle(opciones)

        archivo = rng.choice(IMAGE_INDEX[objetivo["id"]])
        question_id = uuid.uuid4().hex
        respuestas[question_id] = objetivo["id"]

        # La respuesta correcta no se incluye en la carga util
        preguntas.append({
            "questionId": question_id,
            "imageUrl": f"/quiz-images/{objetivo['id']}/{archivo}",
            "options": [{"id": o["id"], "name": o["name"]} for o in opciones],
        })

    _remember(round_id, respuestas)
    return {"roundId": round_id, "questions": preguntas}


def _remember(round_id, respuestas):
    """Guardar la ronda y descartar las mas antiguas si se pasa del tope."""
    _rounds[round_id] = respuestas
    while len(_rounds) > MAX_ACTIVE_ROUNDS:
        _rounds.popitem(last=False)


def check_answer(round_id, question_id, choice_id):
    """Validar la opcion elegida contra la respuesta guardada en el servidor."""
    respuestas = _rounds.get(round_id)
    if respuestas is None or question_id not in respuestas:
        return None

    answer_id = respuestas[question_id]
    return {
        "correct": choice_id == answer_id,
        "answerId": answer_id,
        "answer": get_species(answer_id),
    }
