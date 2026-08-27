"""Curador del banco de imagenes del quiz.

Uso: python build_quiz_images.py
Recorre el dataset Animals-10, evalua candidatas con el modelo entrenado y
conserva por especie las que clasifica correctamente con mayor confianza.
Asi el banco del quiz queda con fotos nitidas y sin ambiguedad.
Salida: quiz_images/<especie>/NN.jpg (recorte cuadrado de 420 px).
"""

import random
import shutil
from pathlib import Path

import torch
from PIL import Image
from torch import nn
from torchvision import models, transforms

from services.species import FOLDER_TO_ID

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE.parent / "archive" / "raw-img"
OUT_DIR = BASE / "quiz_images"
MODEL_DIR = BASE / "models"

# Candidatas evaluadas por especie y cuantas se conservan al final
CANDIDATES_PER_CLASS = 240
KEEP_PER_CLASS = 12
OUT_SIZE = 420
IMG_SIZE = 224

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Mismo preprocesamiento que usa la inferencia en produccion
_tf = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def load_model(labels):
    """Cargar el modelo entrenado en modo evaluacion."""
    model = models.mobilenet_v2()
    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, len(labels))
    state = torch.load(MODEL_DIR / "animals.pt", map_location=DEVICE, weights_only=True)
    model.load_state_dict(state)
    return model.eval().to(DEVICE)


def square_crop(image):
    """Recortar al centro en cuadrado y redimensionar a OUT_SIZE."""
    w, h = image.size
    side = min(w, h)
    left, top = (w - side) // 2, (h - side) // 2
    cropped = image.crop((left, top, left + side, top + side))
    return cropped.resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS)


def main():
    import json

    labels = json.loads((MODEL_DIR / "labels.json").read_text(encoding="utf-8"))
    index_of = {label: i for i, label in enumerate(labels)}
    model = load_model(labels)

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    rng = random.Random(2024)
    resumen = []

    for folder, species_id in FOLDER_TO_ID.items():
        src = DATA_DIR / folder
        archivos = sorted(p for p in src.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
        rng.shuffle(archivos)
        candidatas = archivos[:CANDIDATES_PER_CLASS]
        target = index_of[species_id]

        # Puntuar cada candidata con la confianza que el modelo le da a su clase real
        puntuadas = []
        for lote_inicio in range(0, len(candidatas), 32):
            lote = candidatas[lote_inicio:lote_inicio + 32]
            tensores, validas = [], []
            for ruta in lote:
                try:
                    img = Image.open(ruta).convert("RGB")
                except OSError:
                    continue
                tensores.append(_tf(img))
                validas.append(ruta)
            if not tensores:
                continue
            batch = torch.stack(tensores).to(DEVICE)
            with torch.no_grad():
                probs = torch.softmax(model(batch), dim=1)
            for ruta, fila in zip(validas, probs):
                # Solo sirve si el modelo acierta la especie
                if int(fila.argmax()) == target:
                    puntuadas.append((float(fila[target]), ruta))

        # Conservar las mas confiables
        puntuadas.sort(key=lambda par: par[0], reverse=True)
        elegidas = puntuadas[:KEEP_PER_CLASS]

        destino = OUT_DIR / species_id
        destino.mkdir(parents=True)
        for n, (conf, ruta) in enumerate(elegidas, start=1):
            square_crop(Image.open(ruta).convert("RGB")).save(
                destino / f"{n:02d}.jpg", "JPEG", quality=85, optimize=True
            )

        peor = elegidas[-1][0] if elegidas else 0.0
        resumen.append((species_id, len(elegidas), peor))
        print(f"{species_id:10s} {len(elegidas):2d} imagenes  (confianza minima {peor:.4f})")

    total = sum(n for _, n, _ in resumen)
    peso = sum(p.stat().st_size for p in OUT_DIR.rglob("*.jpg")) / 1_048_576
    print(f"\nTotal: {total} imagenes, {peso:.1f} MB en {OUT_DIR}")


if __name__ == "__main__":
    main()
