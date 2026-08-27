"""Pruebas de integracion: la API completa, extremo a extremo sobre HTTP.

Nivel de prueba: INTEGRACION (caja negra sobre los endpoints de FastAPI).
Cubre la trazabilidad de los requerimientos RF-01 a RF-08.
"""

import pytest

from conftest import subir

pytestmark = pytest.mark.integracion


# --- Estado del servicio ----------------------------------------------------

def test_health_reporta_modelo_y_quiz_listos(client):
    """El chequeo de salud debe confirmar que el modelo y el banco estan cargados."""
    cuerpo = client.get("/health").json()
    assert cuerpo == {"ok": True, "model_ready": True, "quiz_ready": True}


def test_species_publica_las_diez_especies(client):
    """RF: el catalogo expuesto debe traer al menos 10 especies."""
    especies = client.get("/species").json()
    assert len(especies) >= 10
    assert {"id", "name", "icon"} <= set(especies[0])


# --- RF-01, RF-02, RF-07: clasificar una imagen -----------------------------

@pytest.mark.modelo
def test_predict_clasifica_correctamente_un_perro(client, foto_perro):
    """RF-01/RF-02: subir una foto de perro debe devolver la especie perro."""
    respuesta = subir(client, foto_perro)
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["species"]["id"] == "perro"
    assert 0.0 <= cuerpo["confidence"] <= 1.0


@pytest.mark.modelo
def test_predict_clasifica_correctamente_un_elefante(client, foto_elefante):
    """RF-01/RF-02: la clasificacion debe acertar tambien en otra especie."""
    cuerpo = subir(client, foto_elefante).json()
    assert cuerpo["species"]["id"] == "elefante"


@pytest.mark.modelo
def test_predict_responde_siempre_con_una_especie_del_catalogo(client, foto_perro):
    """La especie devuelta debe existir en el catalogo publicado."""
    catalogo = {s["id"] for s in client.get("/species").json()}
    assert subir(client, foto_perro).json()["species"]["id"] in catalogo


@pytest.mark.modelo
def test_predict_acepta_png_ademas_de_jpeg(client, imagen_png):
    """RF-07: el preprocesamiento debe homogeneizar distintos formatos de entrada."""
    respuesta = subir(client, imagen_png, nombre="plano.png", tipo="image/png")
    assert respuesta.status_code == 200


@pytest.mark.modelo
def test_predict_es_determinista(client, foto_perro):
    """La misma imagen debe producir siempre la misma prediccion (modelo en modo eval)."""
    primera = subir(client, foto_perro).json()
    segunda = subir(client, foto_perro).json()
    assert primera["species"]["id"] == segunda["species"]["id"]
    assert primera["confidence"] == pytest.approx(segunda["confidence"], abs=1e-6)


# --- RF-04, RF-05, RF-06: quiz ---------------------------------------------

def test_quiz_round_entrega_una_ronda_completa(client):
    """RF-04: el sistema arma una ronda de preguntas con imagen y opciones."""
    ronda = client.get("/quiz/round").json()
    assert len(ronda["roundId"]) > 0
    assert len(ronda["questions"]) == 6
    for pregunta in ronda["questions"]:
        assert pregunta["imageUrl"].startswith("/quiz-images/")
        assert len(pregunta["options"]) == 3


def test_quiz_muestra_una_imagen_real_y_no_un_icono(client):
    """El enunciado pide mostrar una IMAGEN del animal: debe ser una foto servida por el backend."""
    ronda = client.get("/quiz/round").json()
    for pregunta in ronda["questions"]:
        assert pregunta["imageUrl"].endswith(".jpg")
        imagen = client.get(pregunta["imageUrl"])
        assert imagen.status_code == 200
        assert imagen.headers["content-type"] == "image/jpeg"
        assert len(imagen.content) > 1000


def test_quiz_no_revela_la_respuesta_al_cliente(client):
    """La respuesta correcta se queda en el servidor; el navegador no debe recibirla."""
    ronda = client.get("/quiz/round").json()
    for pregunta in ronda["questions"]:
        assert "answerId" not in pregunta
        assert "imageId" not in pregunta


def test_quiz_check_confirma_una_respuesta_correcta(client):
    """RF-06: elegir el nombre que coincide con la foto debe marcarse como correcto."""
    ronda = client.get("/quiz/round").json()
    pregunta = ronda["questions"][0]
    # La especie correcta se deduce de la ruta de la imagen
    esperada = pregunta["imageUrl"].split("/")[2]
    respuesta = client.post("/quiz/check", json={
        "roundId": ronda["roundId"],
        "questionId": pregunta["questionId"],
        "choiceId": esperada,
    }).json()
    assert respuesta["correct"] is True
    assert respuesta["answerId"] == esperada


def test_quiz_check_detecta_una_respuesta_incorrecta(client):
    """RF-06: elegir un nombre distinto debe marcarse como incorrecto y revelar el correcto."""
    ronda = client.get("/quiz/round").json()
    pregunta = ronda["questions"][0]
    esperada = pregunta["imageUrl"].split("/")[2]
    equivocada = next(o["id"] for o in pregunta["options"] if o["id"] != esperada)
    respuesta = client.post("/quiz/check", json={
        "roundId": ronda["roundId"],
        "questionId": pregunta["questionId"],
        "choiceId": equivocada,
    }).json()
    assert respuesta["correct"] is False
    assert respuesta["answerId"] == esperada
    assert respuesta["answer"]["name"]


def test_quiz_check_rechaza_una_ronda_inexistente(client):
    """Una ronda que el servidor no emitio debe responder 404, no validar a ciegas."""
    respuesta = client.post("/quiz/check", json={
        "roundId": "no-existe", "questionId": "tampoco", "choiceId": "perro",
    })
    assert respuesta.status_code == 404


def test_quiz_check_rechaza_una_especie_desconocida(client):
    """Elegir una especie fuera del catalogo debe responder 400."""
    ronda = client.get("/quiz/round").json()
    respuesta = client.post("/quiz/check", json={
        "roundId": ronda["roundId"],
        "questionId": ronda["questions"][0]["questionId"],
        "choiceId": "dinosaurio",
    })
    assert respuesta.status_code == 400


def test_quiz_check_exige_todos_los_campos(client):
    """Un cuerpo incompleto debe rechazarse con 422 (validacion de esquema)."""
    assert client.post("/quiz/check", json={"choiceId": "perro"}).status_code == 422
