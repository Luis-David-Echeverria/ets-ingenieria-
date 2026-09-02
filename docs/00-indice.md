# Documentación Técnica — ETS Especial

Material técnico del sistema de clasificación de especies de animales para niños.
Sirve de base para el reporte del ETS.

## Contenido

| Archivo | Contenido |
|---------|-----------|
| [01-diagrama-clases.md](01-diagrama-clases.md) | Diagrama de clases (backend + servicios del modelo) |
| [02-casos-de-uso.md](02-casos-de-uso.md) | Diagrama de casos de uso (Niño, Profesor) |
| [03-diagramas-secuencia.md](03-diagramas-secuencia.md) | Secuencias de Identificar y Quiz |
| [04-maquina-estados.md](04-maquina-estados.md) | Máquina de estados del libro y del quiz |
| [05-pruebas-aceptacion.md](05-pruebas-aceptacion.md) | Plan de pruebas, trazabilidad y pruebas de aceptación |
| [06-accesibilidad.md](06-accesibilidad.md) | Conformidad WCAG 2.1 nivel AA y correcciones aplicadas |
| [07-usabilidad.md](07-usabilidad.md) | ISO 9241-11, heurísticas de Nielsen y cuestionario SUS |
| [metricas.md](metricas.md) | Métricas reales del modelo (generado por evaluate.py) |

## Resumen del sistema

**Objetivo:** Clasificar automáticamente ≥10 especies de animales por imagen, con
interfaz amigable para niños de primaria, incluyendo identificación con voz y un
juego de adivinanza.

## Arquitectura general

```mermaid
graph TB
    subgraph Cliente
        FE[Frontend React + Vite<br/>Libro interactivo]
    end
    subgraph Servidor
        BE[Backend FastAPI<br/>REST API]
        SVC[Servicios:<br/>Preprocess · Model · Quiz]
        MODEL[(MobileNetV2<br/>entrenado)]
    end
    FE -->|HTTP/JSON| BE
    BE --> SVC
    SVC --> MODEL

    DS[(Dataset Animals-10)] -.->|entrenamiento offline| MODEL
```

## Stack tecnológico

| Capa | Tecnología |
|------|-----------|
| Frontend | React 19, Vite, Bun, react-pageflip, motion |
| Backend | FastAPI, Uvicorn |
| Modelo | PyTorch + torchvision (MobileNetV2, transfer learning) |
| Voz | Web Speech API (navegador) |
| Dataset | Animals-10 (~26k imágenes, 10 clases) |

## Requerimientos

### Funcionales

| Requerimiento |
|---------------|
| Cargar una imagen y clasificar la especie |
| Devolver la especie predicha con su confianza |
| Reproducir el nombre de la especie en voz alta |
| Mostrar un animal aleatorio en el quiz |
| Presentar opción múltiple con tres nombres |
| Validar la respuesta e indicar si es correcta |
| Preprocesar la imagen: redimensionar y normalizar |
| Mostrar el puntaje final en estrellas |
| Navegar el libro con controles visibles y con el teclado |

### No funcionales

| Requerimiento |
|---------------|
| Interfaz amigable para niños |
| Predicción en menos de 3 segundos |
| Exactitud del modelo mayor o igual a 85 % |
| Ejecutable en local, frontend y backend |
| El modelo debe generalizar y evitar el sobreajuste |
| Validación de entradas en cliente y servidor |
| La interfaz debe cumplir WCAG 2.1 nivel AA |

## Reglas de negocio

- **Umbral de reconocimiento.** El sistema solo reconoce las 10 especies
  entrenadas; si la confianza es menor a 85 %, informa que no pudo reconocer al
  animal.
- **La respuesta correcta siempre se ofrece.** El quiz incluye siempre el nombre
  correcto entre las tres opciones.
- **Distractores de otras especies.** Las dos opciones restantes se eligen
  aleatoriamente entre las demás especies del catálogo.
- **Sin especies repetidas en una ronda.** La regla se aplica en el servidor
  mediante muestreo sin reemplazo, no en la interfaz.
- **La respuesta no viaja al navegador.** El servidor la guarda y la valida
  cuando el niño contesta.
- **Fotografías reales en el quiz.** Las imágenes provienen del dataset y se
  seleccionan automáticamente entre las que el modelo clasifica con mayor
  confianza.

## Cómo ejecutar

**Backend:**
```bash
cd backend
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

**Frontend:**
```bash
cd frontend
bun dev
```

**Re-entrenar el modelo:**
```bash
cd backend
.\.venv\Scripts\python.exe train.py
```

**Evaluar métricas:**
```bash
cd backend
.\.venv\Scripts\python.exe evaluate.py
```
