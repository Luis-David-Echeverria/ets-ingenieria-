"""Calculo del puntaje SUS (System Usability Scale) a partir de las respuestas.

Uso: python calcular_sus.py [ruta_csv]
Lee un CSV con una fila por participante y 10 columnas (r1..r10) con valores
de 1 a 5. Si el archivo no existe, genera una plantilla vacia para llenarla.

Formula estandar de Brooke (1986):
    reactivos impares -> aporte = respuesta - 1
    reactivos pares   -> aporte = 5 - respuesta
    SUS = suma de aportes x 2.5   (rango 0 a 100)
"""

import csv
import statistics
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
RUTA_POR_DEFECTO = BASE.parent / "docs" / "sus-respuestas.csv"

# Encabezados esperados del archivo de respuestas
COLUMNAS = ["participante"] + [f"r{i}" for i in range(1, 11)]

# Enunciados, para poder revisar reactivo por reactivo
REACTIVOS = [
    "Me gustaria usar este sistema con frecuencia en clase",
    "Me parecio innecesariamente complicado",
    "Me parecio facil de usar",
    "Necesitaria apoyo tecnico para poder usarlo",
    "Las funciones del sistema estan bien integradas",
    "Hay demasiada inconsistencia en el sistema",
    "Creo que la mayoria aprenderia a usarlo muy rapido",
    "Me parecio muy incomodo de usar",
    "Me senti muy seguro usando el sistema",
    "Necesite aprender muchas cosas antes de poder usarlo",
]


def puntaje_sus(respuestas):
    """Convertir las 10 respuestas de un participante en un puntaje de 0 a 100."""
    if len(respuestas) != 10:
        raise ValueError("se esperan exactamente 10 respuestas")
    if any(not 1 <= r <= 5 for r in respuestas):
        raise ValueError("cada respuesta debe estar entre 1 y 5")

    total = 0
    for indice, valor in enumerate(respuestas, start=1):
        # Los reactivos pares estan redactados en negativo: se invierten
        total += (valor - 1) if indice % 2 == 1 else (5 - valor)
    return total * 2.5


def adjetivo(puntaje):
    """Traducir el puntaje a la escala de adjetivos de Bangor et al. (2009)."""
    if puntaje >= 85:
        return "Excelente"
    if puntaje >= 72:
        return "Bueno"
    if puntaje >= 68:
        return "Promedio de la industria"
    if puntaje >= 51:
        return "Aceptable, con problemas"
    return "No aceptable"


def crear_plantilla(ruta):
    """Escribir un archivo vacio con los encabezados y cinco participantes."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(COLUMNAS)
        for n in range(1, 6):
            escritor.writerow([f"P{n}"] + [""] * 10)
    print(f"Plantilla creada en {ruta}")
    print("\nReactivos a aplicar (escala 1 a 5):")
    for i, texto in enumerate(REACTIVOS, start=1):
        sentido = "positivo" if i % 2 == 1 else "negativo"
        print(f"  r{i:<2} ({sentido}): {texto}")
    print("\nLlenar el archivo y volver a ejecutar este script.")


def leer_respuestas(ruta):
    """Cargar las filas completas del archivo de respuestas."""
    filas = []
    with ruta.open(encoding="utf-8-sig") as archivo:
        for fila in csv.DictReader(archivo):
            valores = [fila.get(f"r{i}", "").strip() for i in range(1, 11)]
            # Ignorar participantes que aun no tienen respuestas capturadas
            if not all(valores):
                continue
            filas.append((fila.get("participante", "?"), [int(v) for v in valores]))
    return filas


def main():
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else RUTA_POR_DEFECTO

    if not ruta.exists():
        crear_plantilla(ruta)
        return

    filas = leer_respuestas(ruta)
    if not filas:
        print(f"El archivo {ruta} no tiene filas completas todavia.")
        print("Capturar las 10 respuestas de al menos un participante.")
        return

    print(f"Resultados SUS  ({ruta.name})\n")
    print(f"{'Participante':<14}{'Puntaje':>9}  Interpretacion")
    print("-" * 56)

    puntajes = []
    for nombre, respuestas in filas:
        p = puntaje_sus(respuestas)
        puntajes.append(p)
        print(f"{nombre:<14}{p:>9.1f}  {adjetivo(p)}")

    media = statistics.mean(puntajes)
    print("-" * 56)
    print(f"{'Promedio':<14}{media:>9.1f}  {adjetivo(media)}")
    if len(puntajes) > 1:
        print(f"{'Desv. tipica':<14}{statistics.stdev(puntajes):>9.1f}")
    print(f"{'Minimo':<14}{min(puntajes):>9.1f}")
    print(f"{'Maximo':<14}{max(puntajes):>9.1f}")
    print(f"\nParticipantes: {len(puntajes)}   Referencia de la industria: 68.0")


if __name__ == "__main__":
    main()
