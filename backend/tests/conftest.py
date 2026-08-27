"""Configuracion y fixtures compartidas de la suite de pruebas."""

import io
import sys
from pathlib import Path

import pytest
from PIL import Image

# Permitir importar los modulos del backend desde la carpeta de pruebas
BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402


@pytest.fixture(scope="session")
def client():
    """Cliente HTTP de pruebas contra la aplicacion FastAPI."""
    return TestClient(main.app)


@pytest.fixture(scope="session")
def foto_perro():
    """Bytes de una foto real de perro tomada del banco del quiz."""
    ruta = BACKEND / "quiz_images" / "perro" / "01.jpg"
    return ruta.read_bytes()


@pytest.fixture(scope="session")
def foto_elefante():
    """Bytes de una foto real de elefante tomada del banco del quiz."""
    ruta = BACKEND / "quiz_images" / "elefante" / "01.jpg"
    return ruta.read_bytes()


@pytest.fixture
def imagen_png():
    """Generar en memoria un PNG valido de un color plano."""
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), (120, 180, 90)).save(buffer, "PNG")
    return buffer.getvalue()


def subir(client, contenido, nombre="foto.jpg", tipo="image/jpeg"):
    """Enviar un archivo al endpoint de clasificacion."""
    return client.post("/predict", files={"file": (nombre, contenido, tipo)})
