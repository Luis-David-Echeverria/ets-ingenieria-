"""Pruebas de caja negra sobre /predict: particiones de equivalencia y valores limite.

Tecnica 1 - PARTICIONES DE EQUIVALENCIA sobre el archivo recibido:
    P1 (valida)   : imagen abrible, tipo image/*, 0 < tamano <= 10 MB   -> 200
    P2 (invalida) : tipo MIME que no es image/*                          -> 400
    P3 (invalida) : archivo vacio (0 bytes)                              -> 400
    P4 (invalida) : bytes que no abren como imagen                       -> 400
    P5 (invalida) : tamano mayor a 10 MB                                 -> 413

Tecnica 2 - VALORES LIMITE sobre MAX_IMAGE_BYTES (10 MB = 10485760 bytes):
    limite - 1  ->  no debe rechazarse por tamano
    limite      ->  no debe rechazarse por tamano (la comparacion es estricta)
    limite + 1  ->  debe rechazarse con 413
"""

import pytest

from conftest import subir
from main import MAX_IMAGE_BYTES

pytestmark = pytest.mark.limite


# --- Particiones de equivalencia -------------------------------------------

@pytest.mark.modelo
def test_p1_imagen_valida_es_aceptada(client, foto_perro):
    """P1: una foto real dentro del limite debe clasificarse (200)."""
    assert subir(client, foto_perro).status_code == 200


@pytest.mark.parametrize("tipo", ["text/plain", "audio/mpeg", "application/pdf", "video/mp4"])
def test_p2_tipo_mime_que_no_es_imagen_se_rechaza(client, foto_perro, tipo):
    """P2: cualquier MIME fuera de image/* debe rechazarse con 400."""
    respuesta = subir(client, foto_perro, nombre="archivo.bin", tipo=tipo)
    assert respuesta.status_code == 400
    assert "imagen" in respuesta.json()["detail"].lower()


def test_p3_archivo_vacio_se_rechaza(client):
    """P3: cero bytes debe rechazarse con 400 y mensaje claro."""
    respuesta = subir(client, b"")
    assert respuesta.status_code == 400
    assert "vac" in respuesta.json()["detail"].lower()


@pytest.mark.parametrize("basura", [
    b"esto no es una imagen",
    b"\x00\x01\x02\x03\x04\x05",
    b"%PDF-1.4 encabezado falso",
])
def test_p4_bytes_corruptos_se_rechazan(client, basura):
    """P4: bytes con MIME de imagen pero contenido invalido deben dar 400."""
    respuesta = subir(client, basura)
    assert respuesta.status_code == 400
    assert "valida" in respuesta.json()["detail"].lower()


def test_p5_archivo_mayor_al_limite_se_rechaza(client):
    """P5: por encima de 10 MB debe responder 413."""
    respuesta = subir(client, b"\x00" * (MAX_IMAGE_BYTES + 1024))
    assert respuesta.status_code == 413


# --- Valores limite exactos -------------------------------------------------

def test_limite_inferior_justo_debajo_no_se_rechaza_por_tamano(client):
    """10 MB - 1 byte: debe pasar el control de tamano (falla despues por contenido)."""
    respuesta = subir(client, b"\x00" * (MAX_IMAGE_BYTES - 1))
    assert respuesta.status_code == 400  # rechazado por contenido, NO por tamano


def test_limite_exacto_no_se_rechaza_por_tamano(client):
    """10 MB exactos: la comparacion es estricta (>), asi que aun se acepta el tamano."""
    respuesta = subir(client, b"\x00" * MAX_IMAGE_BYTES)
    assert respuesta.status_code == 400  # rechazado por contenido, NO por tamano


def test_limite_superior_justo_arriba_se_rechaza_por_tamano(client):
    """10 MB + 1 byte: primer valor que debe dar 413."""
    respuesta = subir(client, b"\x00" * (MAX_IMAGE_BYTES + 1))
    assert respuesta.status_code == 413
    assert "grande" in respuesta.json()["detail"].lower()


# --- Limites de resolucion de imagen ---------------------------------------

@pytest.mark.modelo
@pytest.mark.parametrize("ancho,alto", [(1, 1), (16, 16), (224, 224), (2000, 30)])
def test_resoluciones_extremas_se_homogeneizan_sin_error(client, ancho, alto):
    """El redimensionamiento debe absorber desde 1x1 hasta proporciones muy alargadas."""
    import io
    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", (ancho, alto), (90, 140, 200)).save(buffer, "PNG")
    respuesta = subir(client, buffer.getvalue(), nombre="x.png", tipo="image/png")
    assert respuesta.status_code == 200
