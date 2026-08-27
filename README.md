# ETS - Clasificador de animales

Sistema de clasificacion de especies de animales para ninos de primaria.
Identifica el animal de una foto y dice su nombre en voz alta, e incluye un
quiz de adivinanza con fotos reales del dataset.

## Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --port 8000
```

Abrir: http://localhost:8000 (el backend sirve tambien el build del frontend).

## Pruebas

Suite completa: 81 pruebas de unidad, integracion, valores limite, reglas de
negocio, rendimiento y accesibilidad.

```bash
cd backend
.venv\Scripts\python.exe -m pytest -v
```

Por categoria:

```bash
.venv\Scripts\python.exe -m pytest -m unitaria -v
.venv\Scripts\python.exe -m pytest -m integracion -v
.venv\Scripts\python.exe -m pytest -m limite -v
.venv\Scripts\python.exe -m pytest -m negocio -v
.venv\Scripts\python.exe -m pytest -m accesibilidad -v
```

## Frontend

Regenerar el build:

```bash
cd frontend
npm install
npm run build
```

Modo desarrollo (con el backend corriendo aparte):

```bash
cd frontend
npm install
npm run dev
```

## Evaluar el modelo

Recalcula las metricas sobre el conjunto de prueba y regenera las graficas y
`docs/metricas.md`. Requiere el dataset en `archive/raw-img/`.

```bash
cd backend
.venv\Scripts\python.exe evaluate.py
```

## Re-entrenar el modelo

```bash
cd backend
.venv\Scripts\python.exe train.py
```

## Regenerar imagenes del quiz y documentacion

```bash
cd backend
.venv\Scripts\python.exe build_quiz_images.py     # banco de fotos del quiz
.venv\Scripts\python.exe capturar_pantallas.py    # capturas (backend encendido)
.venv\Scripts\python.exe gen_documento.py         # Documentacion.docx
.venv\Scripts\python.exe calcular_sus.py          # puntaje SUS de usabilidad
```
