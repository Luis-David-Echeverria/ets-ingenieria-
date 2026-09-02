# Guía de estudio para la evaluación del ETS

**Evaluación:** lunes 13 de julio, 11:00 am, sala 4206.
**Qué evalúan:** (1) la aplicación funcionando completa, (2) la documentación, y
(3) conocimientos de la materia aplicados a tu proyecto.

Esta guía te prepara para los tres puntos. Léela varias veces y asegúrate de poder
**explicar con tus palabras** cada concepto, no solo memorizarlo.

---

## 1. Resumen de tu proyecto (para explicarlo en 1 minuto)

> "Es un sistema web educativo para niños de primaria que identifica especies de
> animales a partir de fotos, usando una red neuronal (deep learning). Tiene dos
> modos: uno para identificar un animal subiendo su foto (y lo dice en voz alta), y
> un quiz donde el niño adivina el nombre del animal. El modelo reconoce 10 especies
> con un 94.6% de exactitud."

**Arquitectura en una frase:** frontend en React (la interfaz tipo libro de cuento),
que se comunica por una API REST (FastAPI en Python) con un modelo de inteligencia
artificial (MobileNetV2) que hace la clasificación.

---

## 2. Transfer Learning (lo más importante que van a preguntar)

### ¿Qué es?

**Transfer learning (aprendizaje por transferencia)** es reutilizar una red neuronal
que **ya fue entrenada** para una tarea, y adaptarla a una tarea nueva y parecida.

En vez de entrenar una red desde cero (que necesitaría millones de imágenes y mucho
tiempo), tomas una red que **ya aprendió a "ver"** y solo le enseñas lo específico de
tu problema.

### La analogía fácil (para explicarlo)

> "Es como una persona que ya sabe dibujar. Si le pides que aprenda a dibujar un animal
> nuevo, no tiene que aprender desde cero qué es una línea, una forma o una sombra; ya
> sabe lo básico y solo aprende los detalles del animal nuevo. La red preentrenada ya
> sabe reconocer bordes, texturas y formas; yo solo le enseño a distinguir mis 10
> animales."

### ¿Por qué funciona?

Una red entrenada con millones de imágenes (como **ImageNet**, que tiene 1.2 millones
de imágenes de 1000 categorías) aprende en sus **primeras capas** a detectar cosas
generales: bordes, colores, texturas, formas. Esas cosas sirven para **cualquier**
imagen. Solo las **últimas capas** son específicas de la tarea. Entonces:

- **Congelamos** las primeras capas (conservan lo que ya saben).
- **Reemplazamos y entrenamos** solo la última capa para nuestras 10 clases.

### Cómo lo aplicaste TÚ en el proyecto

1. Tomaste **MobileNetV2**, ya entrenada en ImageNet.
2. **Congelaste** su base (`features`) para no perder lo que sabe (`requires_grad = False`).
3. **Reemplazaste** la última capa (el "clasificador") por una nueva de **10 salidas**
   (una por especie).
4. Entrenaste **solo esa última capa** con tu dataset de animales (3 épocas).

Por eso entrenó rapidísimo (pocos minutos) y con alta precisión: la red ya sabía "ver",
solo aprendió a nombrar tus 10 animales.

### Frase clave para el examen

> "Usé transfer learning con MobileNetV2 preentrenada en ImageNet: congelé la base
> convolucional y entrené solo una nueva capa clasificadora de 10 clases. Esto me dio
> 94.6% de exactitud entrenando pocos minutos, en lugar de necesitar millones de
> imágenes y días de entrenamiento."

---

## 3. Conceptos de deep learning que pueden preguntar

### ¿Qué es una red neuronal convolucional (CNN)?

Es el tipo de red que se usa para imágenes. Aplica **filtros (convoluciones)** que
recorren la imagen detectando patrones: primero bordes simples, luego formas, luego
objetos completos. MobileNetV2 es una CNN.

### ¿Qué es MobileNetV2?

Una arquitectura de CNN **ligera y eficiente**, diseñada para funcionar rápido incluso
en dispositivos móviles. La elegí porque es rápida de entrenar y de hacer inferencia, y
da buena precisión. Alternativas más pesadas: ResNet50, EfficientNet.

### ¿Qué es una época (epoch)?

Una época es una pasada completa por **todo** el conjunto de entrenamiento. Entrené 3
épocas. Más épocas puede mejorar el modelo pero también puede causar sobreajuste.

### ¿Qué es el sobreajuste (overfitting)?

Cuando el modelo **memoriza** los datos de entrenamiento en vez de **aprender a
generalizar**. Se detecta cuando acierta mucho en entrenamiento pero mal en datos
nuevos. Cómo lo evité:
- **Data augmentation** (volteos, rotaciones, cambios de color): crea variaciones de las
  imágenes para que el modelo no memorice.
- **Dropout** (0.3): "apaga" aleatoriamente neuronas durante el entrenamiento para que
  no dependa de unas pocas.
- **Congelar la base**: al entrenar menos parámetros, hay menos riesgo de memorizar.

### ¿Qué es el preprocesamiento?

Preparar las imágenes antes de dárselas al modelo. En tu caso:
1. **Redimensionar** a 224×224 píxeles (tamaño que espera MobileNetV2).
2. **Normalizar** los valores de los píxeles (con la media y desviación de ImageNet),
   para que estén en el rango que el modelo aprendió.

---

## 4. Las métricas (te van a preguntar qué significan)

Todas se calculan comparando lo que el modelo predijo contra la respuesta correcta.
Se basan en 4 conteos: **VP** (verdaderos positivos), **VN** (verdaderos negativos),
**FP** (falsos positivos), **FN** (falsos negativos).

| Métrica | Qué mide | Fórmula | Tu resultado |
|---------|----------|---------|--------------|
| **Accuracy (exactitud)** | De todo, cuánto acertó | (VP+VN) / total | 94.63% |
| **Precisión** | De lo que dijo "es X", cuánto era X de verdad | VP / (VP+FP) | 94.8% |
| **Sensibilidad (recall)** | De los que SÍ eran X, cuántos detectó | VP / (VP+FN) | 93.4% |
| **Especificidad** | De los que NO eran X, cuántos descartó bien | VN / (VN+FP) | 99.4% |

### Cómo explicar cada una (con el ejemplo de "perro")

- **Precisión:** "De todas las veces que el modelo dijo *perro*, ¿cuántas eran perro de
  verdad? Alta precisión = pocos falsos positivos."
- **Sensibilidad (recall):** "De todos los perros que había, ¿cuántos reconoció como
  perro? Alta sensibilidad = pocos perros se le escaparon."
- **Especificidad:** "De todos los animales que NO eran perro, ¿cuántos correctamente NO
  clasificó como perro?"
- **F1:** promedio balanceado entre precisión y sensibilidad (por si preguntan).

### ¿Qué es la matriz de confusión?

Una tabla que muestra, para cada clase real, qué predijo el modelo. La **diagonal** son
los aciertos; fuera de la diagonal, los errores. En tu proyecto, por ejemplo, la vaca a
veces se confundió con la oveja (32 casos) porque son animales de granja parecidos. Es
útil para ver **qué clases se confunden entre sí**.

### ¿Qué es el conjunto de validación?

Dividiste el dataset: **80% para entrenar** y **20% para validar**. El modelo NUNCA vio
las imágenes de validación durante el entrenamiento, así que sirven para medir si de
verdad **generaliza** (no solo memoriza). Tus 94.6% son sobre esas 5,235 imágenes que
no vio.

---

## 5. Sobre el dataset

- **Nombre:** Animals-10 (de Kaggle).
- **Tamaño:** ~26,000 imágenes, 10 especies.
- **Clases:** perro, gato, caballo, elefante, mariposa, gallina, vaca, oveja, araña, ardilla.
- **Detalle:** las carpetas venían en italiano (cane, gatto, cavallo...) y las mapeé a español.

### El split (división) del dataset

Dividí las ~26,000 imágenes en dos partes:

| Parte | Porcentaje | Cantidad | Para qué |
|-------|-----------|----------|----------|
| **Entrenamiento** | 80% | ~20,900 imgs | El modelo aprende de estas |
| **Validación** | 20% | ~5,235 imgs | Medir si generaliza (nunca las ve al entrenar) |

- El split se hace con `random_split` y una **semilla fija (seed=123)**, para que la
  división sea siempre la misma y los resultados reproducibles.
- **Por qué separar:** si midiera la precisión sobre las mismas imágenes con que entrené,
  el número estaría inflado (el modelo ya las vio). La validación mide el rendimiento
  sobre datos **nuevos**, que es lo que importa.

### Hiperparámetros del entrenamiento (por si preguntan valores concretos)

| Hiperparámetro | Valor | Qué es |
|----------------|-------|--------|
| **Tamaño de imagen** | 224×224 | Entrada que espera MobileNetV2 |
| **Batch size** | 32 | Imágenes procesadas por paso antes de actualizar pesos |
| **Épocas** | 3 | Pasadas completas por el dataset |
| **Optimizador** | Adam | Algoritmo que ajusta los pesos |
| **Learning rate** | 0.001 | Qué tan grande es cada ajuste de los pesos |
| **Función de pérdida** | CrossEntropyLoss | Mide el error en clasificación multiclase |
| **Dropout** | 0.3 | Regularización contra overfitting |

- **Batch size:** en vez de procesar una imagen a la vez (lento) o todas juntas (no cabe
  en memoria), se procesan en lotes de 32.
- **Learning rate:** si es muy alto, el modelo "salta" y no converge; si es muy bajo,
  aprende lentísimo. 0.001 es un valor estándar seguro.
- **Función de pérdida (loss):** un número que mide qué tan equivocado está el modelo.
  El entrenamiento consiste en **minimizar** ese número.
- **Optimizador (Adam):** el algoritmo que decide cómo cambiar los pesos para reducir la
  pérdida. Adam es el más usado por ser rápido y estable.

### Data augmentation aplicado

Durante el entrenamiento, a cada imagen se le aplican transformaciones aleatorias para
que el modelo vea variaciones y no memorice:
- **Volteo horizontal** aleatorio.
- **Rotación** de hasta 12 grados.
- **Cambios de color** (brillo, contraste, saturación).

Esto NO se aplica en validación (ahí las imágenes van tal cual).

---

## 6. Arquitectura del sistema (te pueden preguntar cómo se comunican las partes)

```
NAVEGADOR (niño)                SERVIDOR (Python)
┌─────────────────┐            ┌──────────────────────┐
│  Frontend React │  HTTP/JSON │  Backend FastAPI     │
│  (libro cuento) │ ─────────► │  - /predict          │
│                 │ ◄───────── │  - /quiz             │
└─────────────────┘            │  - /quiz/check       │
                               │        │             │
                               │        ▼             │
                               │  Modelo MobileNetV2  │
                               │  (PyTorch)           │
                               └──────────────────────┘
```

- El **frontend** es la interfaz (React + Vite). Se comunica con el backend por
  **peticiones HTTP** que devuelven **JSON**.
- El **backend** (FastAPI) expone una **API REST** con endpoints. Recibe la imagen,
  la preprocesa, se la pasa al modelo y devuelve la predicción.
- El **modelo** (PyTorch) hace la clasificación.
- La **voz** usa la Web Speech API del navegador (no del servidor).

### ¿Por qué separaste frontend y backend?

Separación de responsabilidades: el frontend se encarga de la presentación y el backend
de la lógica e inferencia del modelo. Esto permite que cada parte evolucione por separado
y es una arquitectura estándar (cliente-servidor).

### ¿Qué es una API REST?

Una forma estándar de comunicar dos sistemas por HTTP usando verbos (GET para pedir
datos, POST para enviar datos) y devolviendo datos en formato JSON. Tu `/predict` es un
POST (envías una imagen), tu `/quiz` es un GET (pides una pregunta).

---

## 6.2 El backend por dentro (la lógica) — te lo van a preguntar

El backend está en **Python con FastAPI**. Se organiza en `main.py` (los endpoints) y
la carpeta `services/` (la lógica separada por responsabilidad).

### Los endpoints (las "puertas" de la API)

| Endpoint | Método | Qué hace | Devuelve |
|----------|--------|----------|----------|
| `/species` | GET | Lista las 10 especies que reconoce | Array de especies (id, nombre, ícono) |
| `/predict` | POST | Recibe una imagen y la clasifica | `{species, confidence}` |
| `/quiz` | GET | Genera una pregunta aleatoria | `{imageId, answerId, options}` |
| `/quiz/check` | POST | Valida la respuesta elegida | `{correct, answerId}` |
| `/health` | GET | Estado del servicio (¿modelo listo?) | `{ok, model_ready}` |

Además, el backend **sirve el frontend**: monta el build (`frontend/dist`) en la ruta
`/`, así que entrar a la raíz muestra la página web.

### Los servicios (carpeta `services/`)

Cada archivo tiene una responsabilidad (esto es **separación de responsabilidades**, un
principio de ingeniería de software):

| Servicio | Responsabilidad |
|----------|-----------------|
| **species.py** | El catálogo de las 10 especies y el mapeo italiano→español del dataset. |
| **preprocess.py** | Convierte la imagen recibida en un tensor (resize 224×224 + normalizar). |
| **model.py** | Carga el modelo entrenado y hace la inferencia (predice la especie). |
| **quiz.py** | Genera preguntas (elige animal + distractores) y valida respuestas. |

### Flujo COMPLETO de una predicción (paso a paso)

Esto es lo más importante que te pueden pedir explicar. Cuando el niño sube una foto:

```
1. El navegador envía POST /predict con la imagen (multipart/form-data)
2. main.py recibe el archivo y lo VALIDA:
   - ¿Es una imagen? (content-type)
   - ¿No está vacía? ¿Pesa menos de 10 MB?
   - ¿Se puede abrir como imagen? (Pillow la verifica)
3. Pasa los bytes a model.predict()
4. preprocess.py convierte la imagen en un TENSOR:
   - Redimensiona a 224x224
   - La pasa a tensor y la normaliza (media/desviación de ImageNet)
   - Agrega la dimensión de "lote" (batch) -> forma [1, 3, 224, 224]
5. El modelo (MobileNetV2) procesa el tensor y da 10 números (uno por clase)
6. softmax convierte esos 10 números en PROBABILIDADES (suman 1)
7. argmax toma el índice de la probabilidad más alta
8. labels.json traduce ese índice a nombre (ej. índice 5 = "gato")
9. Devuelve {species: "Gato", confidence: 0.99} como JSON
10. El frontend muestra el resultado y lo dice en voz alta (si confianza >= 85%)
```

### Conceptos clave del backend (por si preguntan)

**¿Qué es softmax?**
> El modelo da 10 números crudos (llamados *logits*), que pueden ser cualquier valor.
> Softmax los convierte en **probabilidades** entre 0 y 1 que **suman 1**. Así puedo
> decir "94% perro, 3% gato, 2% vaca...". La confianza que muestro es esa probabilidad.

**¿Qué es argmax?**
> Es "el índice del valor más grande". De las 10 probabilidades, argmax me dice cuál es
> la mayor, es decir, la clase que el modelo cree más probable.

**¿Qué es la carga perezosa (lazy loading) del modelo?**
> El modelo NO se carga cuando arranca el servidor, sino la **primera vez** que se usa
> (en la primera predicción). Por eso la primera predicción tarda ~2 segundos y las
> siguientes son inmediatas. Se guarda en memoria (`_model`) para no recargarlo cada vez.
> Es un patrón de optimización.

**¿Por qué `model.eval()` y `torch.no_grad()`?**
> - `model.eval()`: pone el modelo en modo evaluación (desactiva dropout, que solo se usa
>   al entrenar).
> - `torch.no_grad()`: le dice a PyTorch que NO calcule gradientes (que solo se necesitan
>   para entrenar). En inferencia ahorra memoria y va más rápido.

**¿Qué es CORS?**
> Es una seguridad del navegador: por defecto una web no puede llamar a un servidor de
> otro origen (dominio/puerto). Configuré CORS en el backend para **permitir** que el
> frontend (en localhost) pueda llamar a la API.

**¿Cómo genera el quiz una pregunta? (quiz.py)**
> Elige un animal al azar (será la respuesta correcta), toma 2 distractores aleatorios
> distintos, mezcla las 3 opciones, y devuelve la pregunta. La validación (`/quiz/check`)
> solo compara el id del animal mostrado con el id elegido.

### Frase resumen para el examen

> "El backend en FastAPI expone endpoints REST. Cuando llega una foto a `/predict`, la
> valido, la preproceso a un tensor de 224×224 normalizado, la paso por MobileNetV2 que
> da 10 logits, aplico softmax para obtener probabilidades y argmax para la clase más
> probable, y traduzco el índice a nombre con labels.json. El modelo se carga de forma
> perezosa y la inferencia va sin gradientes para ser rápida."

---

## 6.5 El frontend por dentro (componentes y el efecto de dibujo)

El frontend está en **React** y organizado en piezas reutilizables. La idea de diseño
es un **libro de cuento** que se pasa página por página (con la librería `react-pageflip`).

### Componentes principales (carpeta `components/`)

| Componente | Qué hace |
|------------|----------|
| **Book.jsx** | El libro completo: arma las páginas y controla la navegación. |
| **BookCover.jsx** | La portada y contraportada del libro. |
| **Page.jsx** | Una página genérica del libro. |
| **ImageDropzone.jsx** | La zona para subir/arrastrar la foto (con sus validaciones). |
| **AnimalIcon.jsx** | Muestra el ícono de un animal con el efecto de dibujo a mano. |
| **CrayonDefs.jsx** | Define el filtro SVG que crea el efecto crayón (ver abajo). |
| **Stars.jsx** | Las estrellas del puntaje del quiz. |
| **Decorations.jsx** | Adornos (patas, hojas) que decoran las páginas. |

### Páginas del libro (carpeta `sheets/`)

| Página | Qué contiene |
|--------|--------------|
| **IdentifySheet.jsx** | La sección de identificar: subir foto y ver el resultado. |
| **QuizSheet.jsx** | Una pregunta del quiz (el animal y las 3 opciones). |
| **CreditsSheet.jsx** | La contraportada con el puntaje y los créditos. |

### Hooks (lógica reutilizable, carpeta `hooks/`)

| Hook | Qué hace |
|------|----------|
| **useQuizGame.js** | Maneja el estado del quiz: carga las preguntas (sin repetir animal), lleva el puntaje. |
| **useSpeech.js** | Envuelve la Web Speech API para decir texto en voz alta (voz en español). |

> Un **hook** en React es una función reutilizable que encapsula lógica con estado. Los
> usé para no repetir código y separar la lógica de la presentación.

### El efecto de dibujo a mano (crayón) — te lo pueden preguntar

Los íconos de los animales tienen un **temblor** como si estuvieran dibujados a mano con
crayón. Esto NO es una imagen especial: es un **filtro SVG** aplicado por CSS.

**Cómo funciona (concepto):**

1. **`feTurbulence`** genera **ruido** (una textura de manchas aleatorias, tipo Perlin
   noise). Es lo mismo que se usa para simular nubes o mármol.
2. **`feDisplacementMap`** usa ese ruido para **desplazar los píxeles** del ícono: cada
   punto se mueve un poquito según el valor del ruido en esa posición. Eso hace que las
   líneas rectas se vean "tembloronas", como trazadas a mano.
3. Para que **se anime** (el temblor se mueva, efecto "boiling"), un `<animate>` va
   cambiando la **semilla** del ruido cada 0.9 segundos, generando un ruido distinto cada
   vez. Así el trazo parece re-dibujarse constantemente.

**Analogía gamedev (si sabes de shaders):** es equivalente a un shader que aplica un
displacement con una textura de noise animada. El `feTurbulence` es el nodo de ruido y
el `feDisplacementMap` es el desplazamiento de UVs.

**Frase para el examen:**
> "El efecto de dibujo a mano es un filtro SVG: `feTurbulence` genera ruido y
> `feDisplacementMap` desplaza los píxeles del ícono con ese ruido, deformando las líneas
> para que parezcan hechas a mano. Animando la semilla del ruido, el temblor se mueve."

### La voz (Text-to-Speech)

Uso la **Web Speech API** del navegador (`speechSynthesis`), configurada en español. No
requiere servidor ni internet: el navegador convierte el texto (el nombre del animal) en
audio. Por eso funciona incluso offline.

---

## 7. Los diagramas de tu documentación (repásalos)

| Diagrama | Qué muestra | Punto clave |
|----------|-------------|-------------|
| **Clases** | Las clases/servicios del backend y cómo se relacionan | ModelService usa Preprocessor y el AnimalClassifier |
| **Casos de uso** | Qué puede hacer cada actor (Niño, Profesor) | Identificar, jugar quiz, escuchar nombre |
| **Secuencia** | El orden de los mensajes entre componentes | La foto va: frontend → API → preprocess → modelo → respuesta |
| **Máquina de estados** | Los estados por los que pasa el sistema | Portada → Identificar → Quiz → Contraportada |
| **Arquitectura** | Las 3 capas (cliente, servidor, modelo) | Cliente-servidor con API REST |

---

## 8. Validaciones (por si preguntan sobre robustez / calidad del software)

Como es Ingeniería de Software, pueden preguntar cómo manejas errores:

- **En el cliente:** el sistema rechaza archivos que no son imagen (por ejemplo un
  audio) y muy grandes, avisando al usuario.
- **En el servidor:** valida que el archivo sea una imagen válida, que no exceda 10 MB,
  y que los datos del quiz sean correctos. Devuelve códigos de error HTTP (400, 413).
- **Umbral de confianza:** si el modelo no está seguro (menos de 85%), dice "no pude
  reconocer al animal" en vez de dar una respuesta al azar.

---

## 9. Preguntas típicas y cómo responderlas

**¿Por qué elegiste MobileNetV2 y no otra red?**
> Porque es ligera y rápida (diseñada para móviles), entrena rápido y da buena precisión.
> Para 10 clases y un sistema que debe responder rápido, es la opción ideal.

**¿Cómo garantizas que el modelo generaliza y no memoriza?**
> Con data augmentation, dropout, y midiendo sobre un conjunto de validación que el
> modelo nunca vio. Los 94.6% son sobre datos no vistos.

**¿Qué pasa si subo una foto de un animal que no está en las 10 clases?**
> El modelo, al estar forzado a elegir entre 10, daría la más parecida, pero si la
> confianza es menor a 85% el sistema responde "no pude reconocer al animal".

**¿Qué es una imagen para el modelo?**
> Una matriz de números (los píxeles). Una imagen a color de 224×224 es un tensor de
> 224×224×3 (3 canales: rojo, verde, azul).

**¿Qué diferencia hay entre entrenamiento e inferencia?**
> Entrenamiento es cuando el modelo aprende (ajusta sus pesos con los datos). Inferencia
> es cuando ya entrenado, se usa para predecir sobre una imagen nueva. En producción solo
> se hace inferencia.

**¿Por qué usaste PyTorch y no TensorFlow?**
> Porque PyTorch aprovecha la GPU en Windows de forma nativa (TensorFlow ya no lo hace en
> Windows). El entrenamiento en GPU fue de pocos minutos.

**¿Cómo se dice el nombre en voz alta?**
> Con la Web Speech API del navegador (síntesis de voz), configurada en español. No
> requiere internet ni servidor.

**¿Qué mejorarías si tuvieras más tiempo?**
> Más especies, una opción de re-entrenar con fotos nuevas, detección de varios animales
> en una imagen, y persistencia del progreso del niño.

---

## 10. Checklist para el día de la evaluación

- [ ] Llevar la laptop con el proyecto funcionando (probarlo antes de salir de casa).
- [ ] Tener el backend y el frontend listos para arrancar rápido.
- [ ] Tener fotos de animales de prueba a la mano (de las 10 clases).
- [ ] Repasar esta guía, sobre todo **transfer learning** y **las métricas**.
- [ ] Poder explicar cada diagrama de la documentación.
- [ ] Saber dónde está cada cosa en el código por si piden mostrarlo.
- [ ] Tener el `Documentacion.docx` a la mano.

**Consejo final:** no memorices frases; entiende los conceptos para poder explicarlos
con tus palabras y responder repreguntas. Si no sabes algo, es mejor razonar en voz alta
que quedarte callado.
