"""Pruebas de rendimiento del sistema (no del modelo).

Verifican el requerimiento no funcional RNF-02: la prediccion debe responder en
menos de 3 segundos. Se reportan percentiles, no promedios, porque el promedio
esconde los casos lentos.
"""

import statistics
import time

import pytest

from conftest import subir
from services import quiz

pytestmark = pytest.mark.modelo

# Limite declarado en RNF-02
LIMITE_SEGUNDOS = 3.0

# Mediciones por escenario
REPETICIONES = 20


def medir(operacion, veces=REPETICIONES):
    """Ejecutar una operacion varias veces y devolver las latencias en segundos."""
    tiempos = []
    for _ in range(veces):
        inicio = time.perf_counter()
        operacion()
        tiempos.append(time.perf_counter() - inicio)
    return sorted(tiempos)


def percentil(tiempos, fraccion):
    """Obtener el percentil pedido de una lista ya ordenada."""
    indice = min(int(len(tiempos) * fraccion), len(tiempos) - 1)
    return tiempos[indice]


def test_latencia_de_prediccion_cumple_rnf02(client, foto_perro, capsys):
    """RNF-02: el percentil 95 de /predict debe quedar por debajo de 3 segundos."""
    # Descartar la primera llamada: incluye la carga perezosa del modelo
    subir(client, foto_perro)

    tiempos = medir(lambda: subir(client, foto_perro))
    p50, p95 = percentil(tiempos, 0.50), percentil(tiempos, 0.95)

    with capsys.disabled():
        print(f"\n  /predict  n={len(tiempos)}  "
              f"p50={p50 * 1000:.1f} ms  p95={p95 * 1000:.1f} ms  "
              f"max={tiempos[-1] * 1000:.1f} ms  media={statistics.mean(tiempos) * 1000:.1f} ms")

    assert p95 < LIMITE_SEGUNDOS


def test_latencia_de_generacion_de_ronda(client, capsys):
    """Armar una ronda de quiz debe ser practicamente instantaneo."""
    tiempos = medir(lambda: client.get("/quiz/round"))
    p95 = percentil(tiempos, 0.95)

    with capsys.disabled():
        print(f"  /quiz/round  n={len(tiempos)}  "
              f"p50={percentil(tiempos, 0.50) * 1000:.1f} ms  p95={p95 * 1000:.1f} ms")

    assert p95 < 0.5


def test_latencia_de_validacion_de_respuesta(client, capsys):
    """Validar una respuesta debe responder en milisegundos."""
    ronda = client.get("/quiz/round").json()
    pregunta = ronda["questions"][0]
    cuerpo = {
        "roundId": ronda["roundId"],
        "questionId": pregunta["questionId"],
        "choiceId": pregunta["options"][0]["id"],
    }

    tiempos = medir(lambda: client.post("/quiz/check", json=cuerpo))
    p95 = percentil(tiempos, 0.95)

    with capsys.disabled():
        print(f"  /quiz/check  n={len(tiempos)}  "
              f"p50={percentil(tiempos, 0.50) * 1000:.1f} ms  p95={p95 * 1000:.1f} ms")

    assert p95 < 0.2


def test_rendimiento_estable_en_todas_las_especies(client, capsys):
    """La latencia no debe depender de la especie ni del contenido de la foto."""
    tiempos = []
    for especie in quiz.available_species():
        ruta = quiz.IMAGES_DIR / especie["id"] / quiz.IMAGE_INDEX[especie["id"]][0]
        datos = ruta.read_bytes()
        inicio = time.perf_counter()
        subir(client, datos)
        tiempos.append(time.perf_counter() - inicio)

    with capsys.disabled():
        print(f"  /predict por especie  n={len(tiempos)}  "
              f"min={min(tiempos) * 1000:.1f} ms  max={max(tiempos) * 1000:.1f} ms")

    assert max(tiempos) < LIMITE_SEGUNDOS
