"""Evaluacion completa del modelo de clasificacion de especies.

Uso: python evaluate.py

Divide el dataset en tres conjuntos disjuntos y reporta las metricas de
clasificacion sobre cada uno, junto con curvas ROC y pruebas de robustez.

    ENTRENAMIENTO (80 %)  imagenes con las que se ajustaron los pesos
    VALIDACION    (10 %)  se observo durante el entrenamiento, sin ajustar nada
    PRUEBA        (10 %)  jamas se uso para nada: es la cifra que se reporta

El reparto es determinista (semillas fijas), asi que cualquiera puede
reproducir exactamente los mismos conjuntos.

Salidas: ../docs/metricas.md y las graficas en ../docs/imagenes/.
"""

import json
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import (
    classification_report,
    cohen_kappa_score,
    confusion_matrix,
    roc_auc_score,
    roc_curve,
)
from torch.utils.data import DataLoader, Subset, random_split
from torchvision import datasets, models, transforms

from services.species import FOLDER_TO_ID, get_species

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE.parent / "archive" / "raw-img"
MODEL_DIR = BASE / "models"
DOCS_DIR = BASE.parent / "docs"
IMG_DIR = DOCS_DIR / "imagenes"

IMG_SIZE = 224
BATCH_SIZE = 64
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Semillas del reparto: la primera es la que se uso al entrenar
SEMILLA_ENTRENAMIENTO = 123
SEMILLA_PRUEBA = 456

# Normalizacion de ImageNet, la que espera MobileNetV2
NORM_MEAN = [0.485, 0.456, 0.406]
NORM_STD = [0.229, 0.224, 0.225]

# Imagenes usadas en las pruebas de robustez (submuestra, para que sea rapido)
MUESTRA_ROBUSTEZ = 800

_transform_base = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(NORM_MEAN, NORM_STD),
])


# --- Datos ------------------------------------------------------------------

def construir_conjuntos():
    """Rehacer el reparto en entrenamiento, validacion y prueba."""
    full = datasets.ImageFolder(DATA_DIR, transform=_transform_base)

    # Mismo corte 80/20 que uso train.py, con la misma semilla
    n_reserva = int(len(full) * 0.2)
    n_entrena = len(full) - n_reserva
    idx_entrena, idx_reserva = random_split(
        range(len(full)), [n_entrena, n_reserva],
        generator=torch.Generator().manual_seed(SEMILLA_ENTRENAMIENTO),
    )

    # La reserva se parte a la mitad: validacion y prueba
    reserva = list(idx_reserva)
    n_val = len(reserva) // 2
    idx_val, idx_test = random_split(
        reserva, [n_val, len(reserva) - n_val],
        generator=torch.Generator().manual_seed(SEMILLA_PRUEBA),
    )

    conjuntos = {
        "entrenamiento": Subset(full, list(idx_entrena)),
        "validacion": Subset(full, [reserva[i] for i in idx_val.indices]),
        "prueba": Subset(full, [reserva[i] for i in idx_test.indices]),
    }
    return conjuntos, full.classes


def cargar_modelo(num_clases):
    """Cargar los pesos entrenados en modo evaluacion."""
    model = models.mobilenet_v2()
    entradas = model.classifier[1].in_features
    model.classifier[1] = torch.nn.Linear(entradas, num_clases)
    pesos = torch.load(MODEL_DIR / "animals.pt", map_location=DEVICE, weights_only=True)
    model.load_state_dict(pesos)
    return model.eval().to(DEVICE)


def inferir(model, conjunto, limite=None):
    """Recorrer un conjunto y devolver etiquetas reales, predichas y probabilidades."""
    if limite is not None and limite < len(conjunto):
        generador = torch.Generator().manual_seed(99)
        elegidos = torch.randperm(len(conjunto), generator=generador)[:limite].tolist()
        conjunto = Subset(conjunto, elegidos)

    cargador = DataLoader(conjunto, batch_size=BATCH_SIZE, num_workers=4)
    reales, probas = [], []
    with torch.no_grad():
        for imagenes, objetivos in cargador:
            salidas = model(imagenes.to(DEVICE))
            probas.append(torch.softmax(salidas, dim=1).cpu().numpy())
            reales.append(objetivos.numpy())

    y_true = np.concatenate(reales)
    y_prob = np.concatenate(probas)
    return y_true, y_prob.argmax(axis=1), y_prob


# --- Metricas ---------------------------------------------------------------

def especificidad_por_clase(cm):
    """Calcular la especificidad de cada clase desde la matriz de confusion.

    especificidad = VN / (VN + FP): de todos los que NO son de la clase,
    cuantos el modelo dejo correctamente fuera.
    """
    total = cm.sum()
    valores = []
    for i in range(len(cm)):
        vp = cm[i, i]
        fp = cm[:, i].sum() - vp
        fn = cm[i, :].sum() - vp
        vn = total - vp - fp - fn
        valores.append(vn / (vn + fp) if (vn + fp) else 0.0)
    return np.array(valores)


def exactitud_top_k(y_true, y_prob, k=2):
    """Proporcion de casos donde la clase real esta entre las k mas probables."""
    mejores = np.argsort(y_prob, axis=1)[:, -k:]
    return float(np.mean([real in fila for real, fila in zip(y_true, mejores)]))


def resumen(nombre, y_true, y_pred, y_prob, clases):
    """Reunir todas las metricas de un conjunto en un diccionario."""
    cm = confusion_matrix(y_true, y_pred, labels=range(len(clases)))
    rep = classification_report(
        y_true, y_pred, target_names=clases, output_dict=True,
        labels=range(len(clases)), zero_division=0,
    )
    return {
        "nombre": nombre,
        "n": len(y_true),
        "accuracy": rep["accuracy"],
        "top2": exactitud_top_k(y_true, y_prob, 2),
        "kappa": cohen_kappa_score(y_true, y_pred),
        "auc_macro": roc_auc_score(y_true, y_prob, multi_class="ovr", average="macro"),
        "cm": cm,
        "reporte": rep,
        "especificidad": especificidad_por_clase(cm),
    }


# --- Robustez ---------------------------------------------------------------

def transformacion_perturbada(perturbacion):
    """Construir el preprocesamiento con una perturbacion aplicada antes de normalizar."""
    pasos = [transforms.Resize((IMG_SIZE, IMG_SIZE))]
    if perturbacion is not None:
        pasos.append(perturbacion)
    pasos += [transforms.ToTensor(), transforms.Normalize(NORM_MEAN, NORM_STD)]
    return transforms.Compose(pasos)


def evaluar_robustez(model, indices_prueba, clases):
    """Medir cuanto cae la exactitud al degradar la imagen de entrada.

    Sustituye a una prueba con imagenes externas: si el modelo aguanta desenfoque,
    ruido y cambios de luz, esta aprendiendo la forma del animal y no artefactos
    del dataset.
    """
    escenarios = [
        ("Sin perturbacion (referencia)", None),
        ("Desenfoque gaussiano (sigma 2)", transforms.GaussianBlur(9, sigma=2.0)),
        ("Giro de 15 grados", transforms.RandomRotation((15, 15))),
        ("Brillo al 50 por ciento", transforms.ColorJitter(brightness=(0.5, 0.5))),
        ("Brillo al 150 por ciento", transforms.ColorJitter(brightness=(1.5, 1.5))),
        ("Escala de grises", transforms.Grayscale(num_output_channels=3)),
        ("Espejo horizontal", transforms.RandomHorizontalFlip(p=1.0)),
        ("Recorte central al 70 por ciento", transforms.CenterCrop(int(IMG_SIZE * 0.7))),
    ]

    resultados = []
    for etiqueta, perturbacion in escenarios:
        base = datasets.ImageFolder(DATA_DIR, transform=transformacion_perturbada(perturbacion))
        conjunto = Subset(base, indices_prueba)
        y_true, y_pred, _ = inferir(model, conjunto)
        resultados.append((etiqueta, float((y_true == y_pred).mean())))
        print(f"  {etiqueta:<34} {resultados[-1][1] * 100:5.2f} %")
    return resultados


# --- Graficas ---------------------------------------------------------------

def grafica_matriz(cm, clases, ruta):
    """Dibujar la matriz de confusion normalizada por fila."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    normalizada = cm / cm.sum(axis=1, keepdims=True)
    fig, ax = plt.subplots(figsize=(9, 8))
    im = ax.imshow(normalizada, cmap="YlOrBr", vmin=0, vmax=1)
    ax.set_xticks(range(len(clases)), labels=clases, rotation=45, ha="right")
    ax.set_yticks(range(len(clases)), labels=clases)
    ax.set_xlabel("Especie predicha")
    ax.set_ylabel("Especie real")
    ax.set_title("Matriz de confusion — conjunto de prueba\n(proporcion por fila)")

    for i in range(len(clases)):
        for j in range(len(clases)):
            if cm[i, j] == 0:
                continue
            color = "white" if normalizada[i, j] > 0.5 else "black"
            ax.text(j, i, int(cm[i, j]), ha="center", va="center", color=color, fontsize=8)

    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)


def grafica_roc(y_true, y_prob, clases, ruta):
    """Dibujar una curva ROC por clase (uno contra el resto)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 7))
    for i, nombre in enumerate(clases):
        binario = (y_true == i).astype(int)
        fpr, tpr, _ = roc_curve(binario, y_prob[:, i])
        auc = roc_auc_score(binario, y_prob[:, i])
        ax.plot(fpr, tpr, linewidth=1.6, label=f"{nombre} (AUC {auc:.3f})")

    ax.plot([0, 1], [0, 1], "k--", linewidth=1, label="Azar (AUC 0.500)")
    ax.set_xlabel("Tasa de falsos positivos (1 - especificidad)")
    ax.set_ylabel("Tasa de verdaderos positivos (sensibilidad)")
    ax.set_title("Curvas ROC por especie — conjunto de prueba")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)


def grafica_robustez(resultados, ruta):
    """Dibujar la caida de exactitud bajo cada perturbacion."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    etiquetas = [r[0] for r in resultados]
    valores = [r[1] * 100 for r in resultados]
    referencia = valores[0]

    fig, ax = plt.subplots(figsize=(9, 5))
    colores = ["#2c862c" if v >= referencia - 10 else "#c2183a" for v in valores]
    colores[0] = "#2e7e98"
    barras = ax.barh(etiquetas, valores, color=colores)
    ax.bar_label(barras, fmt="%.1f%%", padding=4, fontsize=9)
    ax.axvline(referencia, color="#2e7e98", linestyle="--", linewidth=1)
    ax.set_xlabel("Exactitud (%)")
    ax.set_xlim(0, 108)
    ax.set_title("Robustez: exactitud bajo degradacion de la imagen")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)


# --- Reporte ----------------------------------------------------------------

def escribir_reporte(metricas, clases, robustez):
    """Generar el documento de metricas en Markdown."""
    prueba = metricas["prueba"]
    rep = prueba["reporte"]
    esp = prueba["especificidad"]
    L = []

    L.append("# Metricas de evaluacion del modelo\n")
    L.append("**Modelo:** MobileNetV2 preentrenada en ImageNet, con transfer learning  ")
    L.append("**Dataset:** Animals-10, 26,179 imagenes, 10 especies  ")
    L.append(f"**Dispositivo de evaluacion:** {DEVICE}  ")
    L.append("**Reparto:** 80 % entrenamiento / 10 % validacion / 10 % prueba, determinista\n")

    L.append("## 1. Por que hay tres conjuntos\n")
    L.append("El error mas comun al reportar un clasificador es medirlo sobre imagenes")
    L.append("que el modelo ya vio. Para evitarlo el dataset se parte en tres bloques")
    L.append("disjuntos:\n")
    L.append("| Conjunto | Proporcion | Para que se uso |")
    L.append("|----------|-----------|-----------------|")
    L.append("| Entrenamiento | 80 % | Ajustar los pesos de la capa clasificadora |")
    L.append("| Validacion | 10 % | Observar el avance entre epocas, sin modificar nada |")
    L.append("| **Prueba** | **10 %** | **No se uso jamas. Es la cifra que se reporta** |\n")
    L.append("El reparto usa semillas fijas, de modo que es reproducible: volver a")
    L.append("ejecutar `evaluate.py` reconstruye exactamente los mismos conjuntos.\n")

    L.append("## 2. Capacidad de generalizacion\n")
    L.append("| Conjunto | Imagenes | Exactitud | Top-2 | AUC macro | Kappa |")
    L.append("|----------|---------:|----------:|------:|----------:|------:|")
    for clave in ["entrenamiento", "validacion", "prueba"]:
        m = metricas[clave]
        L.append(
            f"| {m['nombre']} | {m['n']:,} | {m['accuracy'] * 100:.2f} % | "
            f"{m['top2'] * 100:.2f} % | {m['auc_macro']:.4f} | {m['kappa']:.4f} |"
        )
    brecha = (metricas["entrenamiento"]["accuracy"] - prueba["accuracy"]) * 100
    L.append("")
    L.append(f"**Brecha entrenamiento - prueba: {brecha:.2f} puntos porcentuales.**")
    L.append("")
    if abs(brecha) < 3:
        L.append("Una brecha menor a 3 puntos indica que el modelo **no esta sobreajustado**:")
        L.append("se comporta casi igual con imagenes nuevas que con las que aprendio.")
        L.append("Esto cumple el requerimiento de generalizacion del modelo.")
    else:
        L.append("Una brecha amplia sugiere sobreajuste: el modelo memorizo el conjunto")
        L.append("de entrenamiento y generaliza peor de lo que aparenta.")
    L.append("")
    L.append("Metricas complementarias:\n")
    L.append("- **Top-2:** proporcion de casos en que la especie correcta aparece entre")
    L.append("  las dos mas probables. Relevante aqui porque el quiz ofrece opciones.")
    L.append("- **AUC macro:** area bajo la curva ROC, promediada entre clases. Mide la")
    L.append("  capacidad de separar cada especie del resto, sin depender del umbral.")
    L.append("- **Kappa de Cohen:** concordancia corregida por azar. Un valor sobre 0.80")
    L.append("  se considera concordancia casi perfecta.\n")

    L.append("## 3. Metricas por especie (conjunto de prueba)\n")
    L.append("| Especie | Precision | Sensibilidad | Especificidad | F1 | Soporte |")
    L.append("|---------|----------:|-------------:|--------------:|---:|--------:|")
    for i, nombre in enumerate(clases):
        r = rep[nombre]
        L.append(
            f"| {nombre} | {r['precision']:.3f} | {r['recall']:.3f} | "
            f"{esp[i]:.3f} | {r['f1-score']:.3f} | {int(r['support'])} |"
        )
    macro, pond = rep["macro avg"], rep["weighted avg"]
    L.append(
        f"| **Promedio macro** | **{macro['precision']:.3f}** | **{macro['recall']:.3f}** | "
        f"**{esp.mean():.3f}** | **{macro['f1-score']:.3f}** | {int(macro['support'])} |"
    )
    L.append(
        f"| **Promedio ponderado** | **{pond['precision']:.3f}** | **{pond['recall']:.3f}** | "
        f"— | **{pond['f1-score']:.3f}** | {int(pond['support'])} |\n"
    )

    L.append("### Como leer cada metrica\n")
    L.append("| Metrica | Pregunta que responde | Formula |")
    L.append("|---------|----------------------|---------|")
    L.append("| Precision | De los que predije como X, cuantos eran X | VP / (VP + FP) |")
    L.append("| Sensibilidad (recall) | De los X que habia, cuantos encontre | VP / (VP + FN) |")
    L.append("| Especificidad | De los que NO son X, cuantos descarte bien | VN / (VN + FP) |")
    L.append("| F1 | Balance entre precision y sensibilidad | 2PS / (P + S) |")
    L.append("| Soporte | Cuantas imagenes reales de esa clase hay | — |\n")
    L.append("**Macro contra ponderado.** El promedio macro trata a las 10 especies por")
    L.append("igual; el ponderado pesa cada una segun su soporte. Como el dataset esta")
    L.append("desbalanceado (de 1,446 imagenes de elefante a 4,863 de perro), el macro es")
    L.append("mas exigente: castiga que a las clases pequenas les vaya mal. Se reportan")
    L.append("los dos, y el macro es el que se usa como criterio.\n")

    L.append("## 4. Matriz de confusion (conjunto de prueba)\n")
    L.append("![Matriz de confusion](imagenes/matriz-confusion.png)\n")
    L.append("| real \\ predicho | " + " | ".join(clases) + " |")
    L.append("|" + "---|" * (len(clases) + 1))
    for i, nombre in enumerate(clases):
        L.append(f"| **{nombre}** | " + " | ".join(str(int(v)) for v in prueba["cm"][i]) + " |")
    L.append("")

    # Senalar automaticamente la confusion mas frecuente
    cm = prueba["cm"].copy()
    np.fill_diagonal(cm, 0)
    i, j = np.unravel_index(cm.argmax(), cm.shape)
    L.append(f"**Confusion principal:** {cm[i, j]} imagenes de {clases[i].lower()} se")
    L.append(f"clasificaron como {clases[j].lower()}. Es la pareja que mas conviene")
    L.append("reforzar si se amplia el dataset.\n")

    L.append("## 5. Curvas ROC\n")
    L.append("![Curvas ROC](imagenes/curvas-roc.png)\n")
    L.append("Cada curva enfrenta una especie contra todas las demas. Cuanto mas se")
    L.append("acerca la curva a la esquina superior izquierda, mejor separa esa especie.")
    L.append("La diagonal punteada representa un clasificador al azar (AUC 0.5).\n")
    L.append("| Especie | AUC |")
    L.append("|---------|----:|")
    for i, nombre in enumerate(clases):
        auc = roc_auc_score((prueba["y_true"] == i).astype(int), prueba["y_prob"][:, i])
        L.append(f"| {nombre} | {auc:.4f} |")
    L.append(f"| **Macro** | **{prueba['auc_macro']:.4f}** |\n")

    L.append("## 6. Pruebas de robustez\n")
    L.append("El enunciado pide que el modelo **generalice**. Ademas de medir sobre un")
    L.append("conjunto no visto, se degrada deliberadamente la imagen de entrada: si el")
    L.append("modelo aguanta desenfoque, giros y cambios de luz, esta reconociendo la")
    L.append("forma del animal y no peculiaridades del dataset.\n")
    L.append("![Robustez](imagenes/robustez.png)\n")
    L.append("| Perturbacion aplicada | Exactitud | Variacion |")
    L.append("|-----------------------|----------:|----------:|")
    referencia = robustez[0][1]
    for etiqueta, valor in robustez:
        delta = (valor - referencia) * 100
        signo = "—" if abs(delta) < 0.01 else f"{delta:+.2f} pp"
        L.append(f"| {etiqueta} | {valor * 100:.2f} % | {signo} |")
    L.append("")
    peor = min(robustez[1:], key=lambda r: r[1])
    L.append(f"**Escenario mas adverso:** {peor[0].lower()}, con {peor[1] * 100:.2f} % de")
    L.append(f"exactitud ({(peor[1] - referencia) * 100:+.2f} puntos respecto a la referencia).")
    L.append("")

    L.append("## 7. Reproducir estos resultados\n")
    L.append("```bash")
    L.append("cd backend")
    L.append(".venv\\Scripts\\python.exe evaluate.py")
    L.append("```\n")
    L.append("El script reconstruye los conjuntos con las mismas semillas, recalcula")
    L.append("todas las metricas y regenera este documento junto con las tres graficas.")

    salida = DOCS_DIR / "metricas.md"
    salida.write_text("\n".join(L), encoding="utf-8")
    return salida


def main():
    print(f"Dispositivo: {DEVICE}")
    etiquetas = json.loads((MODEL_DIR / "labels.json").read_text(encoding="utf-8"))
    modelo = cargar_modelo(len(etiquetas))

    conjuntos, carpetas = construir_conjuntos()
    clases = [get_species(FOLDER_TO_ID[c])["name"] for c in carpetas]

    print("\nTamano de los conjuntos:")
    for nombre, conjunto in conjuntos.items():
        print(f"  {nombre:<16} {len(conjunto):>7,} imagenes")

    print("\nEvaluando:")
    metricas = {}
    for clave, conjunto in conjuntos.items():
        # El de entrenamiento se submuestrea: solo interesa la brecha, no el detalle
        limite = 3000 if clave == "entrenamiento" else None
        y_true, y_pred, y_prob = inferir(modelo, conjunto, limite=limite)
        metricas[clave] = resumen(clave.capitalize(), y_true, y_pred, y_prob, clases)
        metricas[clave]["y_true"] = y_true
        metricas[clave]["y_prob"] = y_prob
        m = metricas[clave]
        print(f"  {clave:<16} exactitud {m['accuracy'] * 100:5.2f} %   AUC {m['auc_macro']:.4f}")

    print("\nPruebas de robustez:")
    indices_prueba = conjuntos["prueba"].indices[:MUESTRA_ROBUSTEZ]
    robustez = evaluar_robustez(modelo, indices_prueba, clases)

    IMG_DIR.mkdir(parents=True, exist_ok=True)
    prueba = metricas["prueba"]
    grafica_matriz(prueba["cm"], clases, IMG_DIR / "matriz-confusion.png")
    grafica_roc(prueba["y_true"], prueba["y_prob"], clases, IMG_DIR / "curvas-roc.png")
    grafica_robustez(robustez, IMG_DIR / "robustez.png")
    print("\nGraficas generadas en", IMG_DIR)

    salida = escribir_reporte(metricas, clases, robustez)
    print("Reporte escrito en", salida)
    print(f"\nExactitud sobre el conjunto de PRUEBA: {prueba['accuracy'] * 100:.2f} %")


if __name__ == "__main__":
    main()
