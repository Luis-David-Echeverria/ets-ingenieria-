"""Captura automatizada de las pantallas del sistema para la documentacion.

Uso: python capturar_pantallas.py
Requiere el backend corriendo en http://localhost:8000 y Microsoft Edge.

Recorre la aplicacion con un navegador controlado, reproduce cada estado
relevante (incluidos los de exito y de error) y guarda las capturas en
../docs/imagenes/pantallas/. Al ser un script, las pantallas del documento
siempre corresponden a la version actual del sistema.
"""

import io
import random
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parent
SALIDA = BASE.parent / "docs" / "imagenes" / "pantallas"
TEMPORAL = BASE / "_captura_tmp"
URL = "http://localhost:8000"

ANCHO, ALTO = 1280, 900

# Espera tras cada volteo de pagina, en milisegundos
ESPERA_VOLTEO = 1400


def preparar_imagenes_de_prueba():
    """Crear las imagenes que se suben durante el recorrido."""
    TEMPORAL.mkdir(exist_ok=True)

    # Una foto real de perro, tomada del banco curado del quiz
    perro = BASE / "quiz_images" / "perro" / "01.jpg"
    destino_perro = TEMPORAL / "perro.jpg"
    destino_perro.write_bytes(perro.read_bytes())

    # Ruido aleatorio: no representa ninguna especie, cae bajo el umbral
    rng = random.Random(7)
    ruido = Image.new("RGB", (300, 300))
    ruido.putdata([(rng.randrange(256), rng.randrange(256), rng.randrange(256))
                   for _ in range(300 * 300)])
    destino_ruido = TEMPORAL / "ruido.png"
    ruido.save(destino_ruido)

    return destino_perro, destino_ruido


def capturar(pagina, nombre):
    """Guardar una captura con el nombre indicado."""
    ruta = SALIDA / f"{nombre}.png"
    pagina.screenshot(path=str(ruta))
    print(f"  {nombre}.png")


def especie_de(contenedor):
    """Deducir la especie correcta a partir de la ruta de la imagen mostrada."""
    src = contenedor.locator("img.quiz-photo").get_attribute("src")
    return src.split("/")[2]


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    foto_perro, foto_ruido = preparar_imagenes_de_prueba()

    with sync_playwright() as p:
        navegador = p.chromium.launch(channel="msedge")
        contexto = navegador.new_context(viewport={"width": ANCHO, "height": ALTO})
        pagina = contexto.new_page()

        print("Capturando pantallas:")

        # --- Portada -------------------------------------------------------
        pagina.goto(URL, wait_until="networkidle")
        pagina.wait_for_timeout(ESPERA_VOLTEO)
        capturar(pagina, "portada")

        # --- Identificar: estado inicial -----------------------------------
        pagina.goto(f"{URL}/?pagina=1", wait_until="networkidle")
        pagina.wait_for_timeout(ESPERA_VOLTEO)
        capturar(pagina, "identificar")

        # --- Identificar: foco visible con teclado --------------------------
        pagina.keyboard.press("Tab")
        pagina.wait_for_timeout(400)
        capturar(pagina, "identificar-foco-teclado")

        # --- Identificar: animal reconocido ---------------------------------
        pagina.set_input_files("input[type=file]", str(foto_perro))
        pagina.wait_for_selector(".identify-answer", timeout=20000)
        pagina.wait_for_timeout(700)
        capturar(pagina, "identificado")

        # --- Identificar: animal no reconocido ------------------------------
        pagina.goto(f"{URL}/?pagina=1", wait_until="networkidle")
        pagina.wait_for_timeout(ESPERA_VOLTEO)
        pagina.set_input_files("input[type=file]", str(foto_ruido))
        pagina.wait_for_selector(".identify-unknown", timeout=20000)
        pagina.wait_for_timeout(700)
        capturar(pagina, "no-identificado")

        # --- Quiz: pregunta sin responder -----------------------------------
        pagina.goto(f"{URL}/?pagina=3", wait_until="networkidle")
        pagina.wait_for_timeout(ESPERA_VOLTEO)
        pagina.wait_for_selector("img.quiz-photo", timeout=20000)
        capturar(pagina, "quiz-neutral")

        # --- Quiz: respuesta correcta ---------------------------------------
        tarjeta = pagina.locator(".quiz").first
        correcta = especie_de(tarjeta)
        opciones = tarjeta.locator(".name-btn")
        for i in range(opciones.count()):
            boton = opciones.nth(i)
            if boton.get_attribute("class") and correcta.lower() in (
                boton.inner_text().strip().lower().replace("ñ", "n")
            ):
                boton.click()
                break
        pagina.wait_for_timeout(900)
        capturar(pagina, "quiz-correcto")

        # --- Quiz: respuesta incorrecta -------------------------------------
        pagina.goto(f"{URL}/?pagina=4", wait_until="networkidle")
        pagina.wait_for_timeout(ESPERA_VOLTEO)
        pagina.wait_for_selector("img.quiz-photo", timeout=20000)
        tarjeta = pagina.locator(".quiz").first
        correcta = especie_de(tarjeta)
        opciones = tarjeta.locator(".name-btn")
        for i in range(opciones.count()):
            boton = opciones.nth(i)
            texto = boton.inner_text().strip().lower().replace("ñ", "n")
            if correcta.lower() not in texto:
                boton.click()
                break
        pagina.wait_for_timeout(900)
        capturar(pagina, "quiz-incorrecto")

        # --- Contraportada ---------------------------------------------------
        pagina.goto(f"{URL}/?pagina=9", wait_until="networkidle")
        pagina.wait_for_timeout(ESPERA_VOLTEO)
        capturar(pagina, "contraportada")

        navegador.close()

    # Limpiar los archivos temporales del recorrido
    for archivo in TEMPORAL.iterdir():
        archivo.unlink()
    TEMPORAL.rmdir()

    print(f"\nCapturas guardadas en {SALIDA}")


if __name__ == "__main__":
    main()
