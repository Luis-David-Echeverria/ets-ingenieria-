# Plan de Pruebas y Pruebas de Aceptación

Este documento describe la estrategia de pruebas del sistema, las técnicas
aplicadas y los resultados obtenidos. Todas las pruebas son **automatizadas y
reproducibles**: se ejecutan con un solo comando y su código está en
`backend/tests/`.

```bash
cd backend
.venv\Scripts\python.exe -m pytest -v
```

---

## 1. Estrategia de pruebas

Se aplican los cuatro niveles clásicos de prueba de software:

| Nivel | Qué verifica | Archivo | Casos |
|-------|--------------|---------|------:|
| **Unitario** | Cada módulo aislado: preprocesamiento, catálogo, generación de quiz | `test_unitarias.py` | 16 |
| **Integración** | La API completa sobre HTTP, extremo a extremo | `test_integracion_api.py` | 15 |
| **Sistema** | Rendimiento y accesibilidad del sistema en conjunto | `test_rendimiento.py`, `test_accesibilidad.py` | 25 |
| **Aceptación** | Reglas de negocio y requerimientos del enunciado | `test_reglas_negocio.py`, `test_valores_limite.py` | 25 |
| | | **Total** | **81** |

### Técnicas de diseño de casos de prueba

| Técnica | Dónde se aplica |
|---------|-----------------|
| **Particiones de equivalencia** | Clasificación de las entradas de `/predict` en cinco clases: válida, MIME incorrecto, archivo vacío, bytes corruptos, tamaño excedido |
| **Análisis de valores límite** | Frontera de 10 MB en `MAX_IMAGE_BYTES`: se prueban límite−1, límite exacto y límite+1 |
| **Tabla de decisión** | Umbral de confianza de 0.85: reconocido frente a no reconocido |
| **Pruebas de caja blanca** | Módulos internos (`preprocess`, `quiz`, `species`) probados conociendo su implementación |
| **Pruebas de caja negra** | La API se prueba solo por su contrato HTTP, sin conocer el interior |
| **Muestreo repetido** | Las reglas del quiz se verifican sobre 200 rondas generadas, no sobre una sola ejecución, porque el generador es aleatorio |

---

## 2. Matriz de trazabilidad

Cada requerimiento del sistema queda cubierto por al menos un caso de prueba.

| Requerimiento | Descripción | Casos de prueba que lo cubren |
|---------------|-------------|-------------------------------|
| RF-01 | Cargar imagen y clasificar la especie | `test_predict_clasifica_correctamente_un_perro`, `..._un_elefante` |
| RF-02 | Devolver especie con su confianza | `test_predict_responde_siempre_con_una_especie_del_catalogo`, `test_rn01_la_confianza_siempre_es_una_probabilidad_valida` |
| RF-03 | Reproducir el nombre en voz alta | Verificación manual: la síntesis ocurre en el navegador |
| RF-04 | Mostrar un animal aleatorio en el quiz | `test_quiz_round_entrega_una_ronda_completa`, `test_quiz_muestra_una_imagen_real_y_no_un_icono` |
| RF-05 | Opción múltiple con 3 nombres | `test_cada_pregunta_ofrece_tres_opciones`, `test_las_opciones_de_una_pregunta_no_se_repiten` |
| RF-06 | Validar la respuesta e indicar si es correcta | `test_quiz_check_confirma_una_respuesta_correcta`, `..._detecta_una_respuesta_incorrecta` |
| RF-07 | Preprocesar la imagen | `test_preprocess_devuelve_tensor_con_dimension_de_lote`, `..._homogeneiza_cualquier_resolucion` |
| RF-08 | Mostrar el puntaje final | Verificación manual al terminar la ronda |
| RNF-01 | Interfaz amigable para niños | Evaluación heurística y SUS, en [07-usabilidad.md](07-usabilidad.md) |
| RNF-02 | Predicción en menos de 3 s | `test_latencia_de_prediccion_cumple_rnf02` |
| RNF-03 | Exactitud del modelo ≥ 85 % | 94.84 % sobre el conjunto de prueba, en [metricas.md](metricas.md) |
| RNF-04 | Ejecutable en local | `test_health_reporta_modelo_y_quiz_listos` |
| RNF-05 | El modelo debe generalizar | Brecha entrenamiento−prueba de 0.12 pp y pruebas de robustez, en [metricas.md](metricas.md) |
| RN-01 | Umbral de confianza de 0.85 | `test_rn01_las_imagenes_del_banco_superan_el_umbral`, `..._una_imagen_sin_animal_no_deberia_superar_el_umbral` |
| RN-02 | La respuesta correcta siempre está entre las opciones | `test_rn02_la_respuesta_correcta_siempre_esta_entre_las_opciones` |
| RN-03 | Distractores de otras especies | `test_rn03_los_distractores_son_especies_distintas_a_la_correcta` |
| RN-04 | Sin especies repetidas en una ronda | `test_rn04_ninguna_especie_se_repite_dentro_de_una_ronda`, `..._a_traves_de_la_api` |

---

## 3. Pruebas funcionales de aceptación

| Caso de prueba | Entrada | Resultado esperado | Estado |
|----------------|---------|--------------------|--------|
| Identificar un perro | Foto de perro | Predice "Perro" y lo dice en voz alta | Automatizada — pasa |
| Identificar un elefante | Foto de elefante | Predice "Elefante" | Automatizada — pasa |
| Formatos distintos | PNG y JPEG | Ambos se clasifican | Automatizada — pasa |
| Determinismo | La misma foto dos veces | Idéntica predicción y confianza | Automatizada — pasa |
| Reproducción de voz | Identificar un animal | El sistema pronuncia el nombre en español | Manual — pasa |
| Generar ronda de quiz | Entrar al juego | 6 preguntas, cada una con foto y 3 opciones | Automatizada — pasa |
| El quiz usa fotos reales | Ver cualquier pregunta | La imagen es un JPEG del dataset, no un pictograma | Automatizada — pasa |
| Responder correctamente | Elegir el nombre correcto | Marca verde con la etiqueta "Correcta" | Automatizada — pasa |
| Responder incorrectamente | Elegir nombre equivocado | Marca roja, revela el correcto | Automatizada — pasa |
| Puntaje final | Terminar el quiz | Muestra estrellas según aciertos | Manual — pasa |
| Reinicio del quiz | Volver a la portada | Preguntas nuevas, identificadores distintos | Automatizada — pasa |
| Navegación por teclado | Pulsar flechas y Tab | El libro se recorre sin ratón | Automatizada — pasa |

## 4. Pruebas de robustez y validación de entradas

Diseñadas con particiones de equivalencia y valores límite.

| Partición o límite | Entrada | Esperado | Estado |
|--------------------|---------|----------|--------|
| Entrada válida | JPEG de 4 MB | HTTP 200 con la especie | Pasa |
| Tipo que no es imagen | `text/plain`, `audio/mpeg`, `application/pdf`, `video/mp4` | HTTP 400 | Pasa (4 casos) |
| Archivo vacío | 0 bytes | HTTP 400 "El archivo está vacío" | Pasa |
| Bytes corruptos | Basura con tipo de imagen | HTTP 400 "no es una imagen válida" | Pasa (3 casos) |
| Tamaño excedido | 10 MB + 1 KB | HTTP 413 | Pasa |
| Límite menos uno | 10 485 759 bytes | No se rechaza por tamaño | Pasa |
| Límite exacto | 10 485 760 bytes | No se rechaza por tamaño | Pasa |
| Límite más uno | 10 485 761 bytes | HTTP 413 | Pasa |
| Resoluciones extremas | 1×1, 16×16, 224×224, 2000×30 | Todas se homogeneízan | Pasa (4 casos) |
| Ronda inexistente | Identificador de ronda inventado | HTTP 404, no valida a ciegas | Pasa |
| Especie desconocida | Opción fuera del catálogo | HTTP 400 | Pasa |
| Cuerpo incompleto | Falta el identificador de ronda | HTTP 422, validación de esquema | Pasa |

> **Nota sobre el límite exacto:** la comparación en el código es estricta
> (`len(data) > MAX_IMAGE_BYTES`), por lo que 10 MB exactos se aceptan y el
> primer valor rechazado es 10 MB + 1 byte. Las tres pruebas de frontera
> documentan ese comportamiento de forma explícita.

## 5. Pruebas de rendimiento

Medidas sobre 20 ejecuciones por escenario. Se reportan percentiles porque el
promedio esconde los casos lentos.

| Operación | p50 | p95 | Requisito | Estado |
|-----------|----:|----:|-----------|--------|
| `POST /predict` | 32.7 ms | 36.7 ms | Menos de 3 segundos | Cumple, con margen de 80× |
| `GET /quiz/round` | 3.5 ms | 7.9 ms | < 500 ms | Cumple |
| `POST /quiz/check` | 3.9 ms | 5.7 ms | < 200 ms | Cumple |
| `/predict` en las 10 especies | — | 38.0 ms máx. | < 3 s | Cumple |

> La primera predicción tras arrancar el servidor tarda unos segundos porque
> carga el modelo en memoria; las pruebas la descartan de forma explícita para
> medir el estado estacionario.

## 6. Pruebas de accesibilidad

21 pruebas automatizadas sobre criterios WCAG 2.1 nivel AA. El detalle, la
tabla de conformidad y las no conformidades conocidas están en
[06-accesibilidad.md](06-accesibilidad.md).

| Criterio | Verificación | Estado |
|----------|--------------|--------|
| 1.1.1 Contenido no textual | Toda imagen declara `alt` | Pasa |
| 1.4.1 Uso del color | El acierto se rotula con texto, no solo con verde | Pasa |
| 1.4.3 Contraste mínimo | Todos los pares ≥ 4.5:1 | Pasa |
| 2.1.1 Teclado | Libro y carga de foto operables sin ratón | Pasa |
| 2.4.7 Foco visible | Regla `:focus-visible` con contorno de 4 px | Pasa |
| 2.5.5 Tamaño del objetivo | Controles de 44 px de alto mínimo | Pasa |
| 3.1.1 Idioma | `lang="es"` declarado | Pasa |
| 4.1.3 Mensajes de estado | Regiones `aria-live` en los tres puntos de cambio | Pasa |

## 7. Pruebas de rendimiento del modelo

Sobre el conjunto de **prueba**, que nunca se usó para entrenar ni para
seleccionar el modelo. Detalle completo en [metricas.md](metricas.md).

| Métrica | Valor | Requisito | Estado |
|---------|------:|-----------|--------|
| Exactitud (conjunto de prueba) | **94.84 %** | Mayor o igual a 85 % | Supera |
| Exactitud Top-2 | 98.13 % | — | — |
| Precisión (macro) | 0.951 | Requerida por el enunciado | Sí |
| Sensibilidad (macro) | 0.935 | Requerida por el enunciado | Sí |
| Especificidad (macro) | 0.994 | Requerida por el enunciado | Sí |
| F1 (macro) | 0.941 | — | — |
| AUC macro | 0.9977 | — | — |
| Kappa de Cohen | 0.9411 | > 0.80 = casi perfecta | Supera |
| Brecha entrenamiento − prueba | 0.12 pp | Sin sobreajuste | Cumple |

### Condiciones de la evaluación

- **Dataset:** Animals-10, 26 179 imágenes, 10 especies.
- **Reparto:** 80 % entrenamiento (20 944), 10 % validación (2 617), 10 % prueba (2 618).
- **Semillas fijas:** 123 para el corte inicial, 456 para separar validación de prueba. El reparto es reproducible.
- **Hardware:** GPU NVIDIA, CUDA disponible.
- **Modelo:** MobileNetV2 con transfer learning, base congelada, 3 épocas.

## 8. Resultado de la ejecución

```
================== test session starts ==================
collected 81 items

tests\test_accesibilidad.py .....................  [ 25%]
tests\test_integracion_api.py ...............      [ 44%]
tests\test_reglas_negocio.py ........              [ 54%]
tests\test_rendimiento.py ....                     [ 59%]
tests\test_unitarias.py ................           [ 79%]
tests\test_valores_limite.py .................     [100%]

================== 81 passed in 3.28s ===================
```

## 9. Pruebas pendientes

Se declaran de forma explícita las que aún no se han ejecutado:

| Prueba | Motivo | Cómo completarla |
|--------|--------|------------------|
| Sesiones de usabilidad con usuarios reales | Requiere participantes | Protocolo y cuestionario listos en [07-usabilidad.md](07-usabilidad.md); bastan 5 participantes |
| Verificación con lector de pantalla comercial | No se dispone de NVDA/JAWS instalado | Recorrer la interfaz con NVDA y registrar los anuncios |
| Pruebas del frontend con Vitest | Se priorizó la cobertura del backend y de accesibilidad | Añadir Vitest y probar los componentes de React de forma aislada |
