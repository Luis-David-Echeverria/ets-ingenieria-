# Metricas de evaluacion del modelo

**Modelo:** MobileNetV2 preentrenada en ImageNet, con transfer learning  
**Dataset:** Animals-10, 26,179 imagenes, 10 especies  
**Dispositivo de evaluacion:** cuda  
**Reparto:** 80 % entrenamiento / 10 % validacion / 10 % prueba, determinista

## 1. Por que hay tres conjuntos

El error mas comun al reportar un clasificador es medirlo sobre imagenes
que el modelo ya vio. Para evitarlo el dataset se parte en tres bloques
disjuntos:

| Conjunto | Proporcion | Para que se uso |
|----------|-----------|-----------------|
| Entrenamiento | 80 % | Ajustar los pesos de la capa clasificadora |
| Validacion | 10 % | Observar el avance entre epocas, sin modificar nada |
| **Prueba** | **10 %** | **No se uso jamas. Es la cifra que se reporta** |

El reparto usa semillas fijas, de modo que es reproducible: volver a
ejecutar `evaluate.py` reconstruye exactamente los mismos conjuntos.

## 2. Capacidad de generalizacion

| Conjunto | Imagenes | Exactitud | Top-2 | AUC macro | Kappa |
|----------|---------:|----------:|------:|----------:|------:|
| Entrenamiento | 3,000 | 94.97 % | 98.60 % | 0.9984 | 0.9427 |
| Validacion | 2,617 | 94.42 % | 98.24 % | 0.9980 | 0.9362 |
| Prueba | 2,618 | 94.84 % | 98.13 % | 0.9977 | 0.9411 |

**Brecha entrenamiento - prueba: 0.12 puntos porcentuales.**

Una brecha menor a 3 puntos indica que el modelo **no esta sobreajustado**:
se comporta casi igual con imagenes nuevas que con las que aprendio.
Esto cumple el requerimiento de generalización del modelo.

Metricas complementarias:

- **Top-2:** proporcion de casos en que la especie correcta aparece entre
  las dos mas probables. Relevante aqui porque el quiz ofrece opciones.
- **AUC macro:** area bajo la curva ROC, promediada entre clases. Mide la
  capacidad de separar cada especie del resto, sin depender del umbral.
- **Kappa de Cohen:** concordancia corregida por azar. Un valor sobre 0.80
  se considera concordancia casi perfecta.

## 3. Metricas por especie (conjunto de prueba)

| Especie | Precision | Sensibilidad | Especificidad | F1 | Soporte |
|---------|----------:|-------------:|--------------:|---:|--------:|
| Perro | 0.913 | 0.981 | 0.979 | 0.946 | 480 |
| Caballo | 0.965 | 0.944 | 0.996 | 0.954 | 266 |
| Elefante | 0.959 | 0.953 | 0.998 | 0.956 | 149 |
| Mariposa | 0.972 | 0.956 | 0.998 | 0.964 | 183 |
| Gallina | 0.951 | 0.967 | 0.994 | 0.959 | 300 |
| Gato | 0.992 | 0.826 | 1.000 | 0.901 | 155 |
| Vaca | 0.950 | 0.855 | 0.996 | 0.900 | 200 |
| Oveja | 0.859 | 0.958 | 0.988 | 0.906 | 191 |
| Araña | 0.982 | 0.984 | 0.996 | 0.983 | 512 |
| Ardilla | 0.966 | 0.923 | 0.998 | 0.944 | 182 |
| **Promedio macro** | **0.951** | **0.935** | **0.994** | **0.941** | 2618 |
| **Promedio ponderado** | **0.950** | **0.948** | — | **0.948** | 2618 |

### Como leer cada metrica

| Metrica | Pregunta que responde | Formula |
|---------|----------------------|---------|
| Precision | De los que predije como X, cuantos eran X | VP / (VP + FP) |
| Sensibilidad (recall) | De los X que habia, cuantos encontre | VP / (VP + FN) |
| Especificidad | De los que NO son X, cuantos descarte bien | VN / (VN + FP) |
| F1 | Balance entre precision y sensibilidad | 2PS / (P + S) |
| Soporte | Cuantas imagenes reales de esa clase hay | — |

**Macro contra ponderado.** El promedio macro trata a las 10 especies por
igual; el ponderado pesa cada una segun su soporte. Como el dataset esta
desbalanceado (de 1,446 imagenes de elefante a 4,863 de perro), el macro es
mas exigente: castiga que a las clases pequenas les vaya mal. Se reportan
los dos, y el macro es el que se usa como criterio.

## 4. Matriz de confusion (conjunto de prueba)

![Matriz de confusion](imagenes/matriz-confusion.png)

| real \ predicho | Perro | Caballo | Elefante | Mariposa | Gallina | Gato | Vaca | Oveja | Araña | Ardilla |
|---|---|---|---|---|---|---|---|---|---|---|
| **Perro** | 471 | 2 | 0 | 0 | 3 | 0 | 0 | 3 | 1 | 0 |
| **Caballo** | 5 | 251 | 3 | 0 | 0 | 0 | 5 | 2 | 0 | 0 |
| **Elefante** | 2 | 1 | 142 | 0 | 0 | 0 | 1 | 3 | 0 | 0 |
| **Mariposa** | 1 | 0 | 0 | 175 | 3 | 0 | 0 | 0 | 3 | 1 |
| **Gallina** | 4 | 0 | 0 | 1 | 290 | 0 | 1 | 2 | 0 | 2 |
| **Gato** | 22 | 0 | 0 | 0 | 1 | 128 | 0 | 2 | 0 | 2 |
| **Vaca** | 5 | 5 | 2 | 0 | 0 | 0 | 171 | 17 | 0 | 0 |
| **Oveja** | 2 | 1 | 1 | 0 | 2 | 0 | 2 | 183 | 0 | 0 |
| **Araña** | 1 | 0 | 0 | 4 | 2 | 0 | 0 | 0 | 504 | 1 |
| **Ardilla** | 3 | 0 | 0 | 0 | 4 | 1 | 0 | 1 | 5 | 168 |

**Confusion principal:** 22 imagenes de gato se
clasificaron como perro. Es la pareja que mas conviene
reforzar si se amplia el dataset.

## 5. Curvas ROC

![Curvas ROC](imagenes/curvas-roc.png)

Cada curva enfrenta una especie contra todas las demas. Cuanto mas se
acerca la curva a la esquina superior izquierda, mejor separa esa especie.
La diagonal punteada representa un clasificador al azar (AUC 0.5).

| Especie | AUC |
|---------|----:|
| Perro | 0.9974 |
| Caballo | 0.9977 |
| Elefante | 0.9990 |
| Mariposa | 0.9994 |
| Gallina | 0.9981 |
| Gato | 0.9959 |
| Vaca | 0.9956 |
| Oveja | 0.9960 |
| Araña | 0.9993 |
| Ardilla | 0.9984 |
| **Macro** | **0.9977** |

## 6. Pruebas de robustez

El enunciado pide que el modelo **generalice**. Ademas de medir sobre un
conjunto no visto, se degrada deliberadamente la imagen de entrada: si el
modelo aguanta desenfoque, giros y cambios de luz, esta reconociendo la
forma del animal y no peculiaridades del dataset.

![Robustez](imagenes/robustez.png)

| Perturbacion aplicada | Exactitud | Variacion |
|-----------------------|----------:|----------:|
| Sin perturbacion (referencia) | 94.50 % | — |
| Desenfoque gaussiano (sigma 2) | 80.88 % | -13.62 pp |
| Giro de 15 grados | 92.00 % | -2.50 pp |
| Brillo al 50 por ciento | 92.50 % | -2.00 pp |
| Brillo al 150 por ciento | 91.12 % | -3.37 pp |
| Escala de grises | 89.50 % | -5.00 pp |
| Espejo horizontal | 93.50 % | -1.00 pp |
| Recorte central al 70 por ciento | 92.88 % | -1.62 pp |

**Escenario mas adverso:** desenfoque gaussiano (sigma 2), con 80.88 % de
exactitud (-13.62 puntos respecto a la referencia).

## 7. Reproducir estos resultados

```bash
cd backend
.venv\Scripts\python.exe evaluate.py
```

El script reconstruye los conjuntos con las mismas semillas, recalcula
todas las metricas y regenera este documento junto con las tres graficas.