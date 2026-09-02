# Accesibilidad — Conformidad WCAG 2.1

El sistema está dirigido a niños de primaria, un grupo donde la accesibilidad no
es un extra: incluye a niños con daltonismo, con baja visión, con dificultades
motrices finas y a quienes todavía no leen con fluidez.

La evaluación se realizó contra las **Pautas de Accesibilidad para el Contenido
Web (WCAG) 2.1**, del W3C, apuntando al **nivel AA**, que es el nivel de
referencia habitual en normativa pública.

**Método de evaluación:**

1. Revisión automática de criterios verificables sobre el código fuente
   (`backend/tests/test_accesibilidad.py`, 21 pruebas ejecutables).
2. Cálculo de relaciones de contraste con la fórmula oficial de WCAG.
3. Recorrido manual de la interfaz usando únicamente el teclado.

---

## 1. Tabla de conformidad

| Criterio | Nivel | Estado | Evidencia |
|----------|-------|--------|-----------|
| 1.1.1 Contenido no textual | A | Cumple | Toda imagen declara `alt`; los iconos decorativos lo llevan vacío para que el lector los ignore. Prueba `test_1_1_1_...` |
| 1.3.1 Información y relaciones | A | Cumple | Encabezados reales (`h2`), `nav` con `aria-label`, lista para los accesos directos |
| 1.4.1 Uso del color | A | Cumple | El acierto/error se rotula con texto ("Correcta", "Tu respuesta"), no solo con verde/rojo. Prueba `test_1_4_1_...` |
| 1.4.3 Contraste mínimo | AA | Cumple | Todos los pares texto/fondo ≥ 4.5:1. Ver tabla de contraste abajo |
| 1.4.4 Redimensionar texto | AA | **Parcial** | El texto escala con el zoom del navegador, pero el libro tiene dimensiones fijas en píxeles |
| 1.4.10 Reflujo | AA | **Parcial** | Se habilitó desplazamiento vertical para que nada quede recortado; el libro no re-fluye a 320 px de ancho |
| 1.4.11 Contraste no textual | AA | Cumple | Los botones llevan borde de 3–4 px y contorno oscuro que los separa del fondo |
| 2.1.1 Teclado | A | Cumple | Flechas ← → pasan página; navegación con botones; la zona de carga responde a Enter y Espacio. Pruebas `test_2_1_1_...` |
| 2.1.2 Sin trampas de teclado | A | Cumple | Ningún componente retiene el foco; el recorrido de tabulación es cíclico |
| 2.3.3 Animación por interacción | AAA | Cumple | Se respeta `prefers-reduced-motion`: quien lo configure no ve el volteo animado |
| 2.4.2 Título de página | A | Cumple | "ETS Especial" (antes decía solo "ETS") |
| 2.4.3 Orden del foco | A | Cumple | El orden sigue la lectura: contenido de la página y luego la barra de navegación |
| 2.4.7 Foco visible | AA | Cumple | Contorno de 4 px con separación de 3 px en todo control enfocado |
| 2.5.5 Tamaño del objetivo | AAA | Cumple | Controles de 44 px de alto mínimo, pensados para manos pequeñas |
| 3.1.1 Idioma de la página | A | Cumple | `lang="es"`, necesario también para que la voz pronuncie en español |
| 3.2.4 Identificación coherente | AA | Cumple | Los mismos controles se ven y se comportan igual en todas las páginas |
| 3.3.1 Identificación de errores | A | Cumple | Los errores de carga se anuncian con `role="alert"` y en lenguaje sencillo |
| 4.1.2 Nombre, función y valor | A | Cumple | La zona de carga expone `role="button"` y `aria-label` descriptivo |
| 4.1.3 Mensajes de estado | AA | Cumple | El resultado, la respuesta del quiz y la posición viven en regiones `aria-live`. Prueba `test_4_1_3_...` |

---

## 2. Contraste de color: antes y después

La paleta original era cálida y agradable a la vista, pero **los botones que el
niño toca no alcanzaban el mínimo legal de contraste**. Se corrigieron
conservando el mismo tono (matiz y saturación), solo bajando la luminosidad.

| Elemento | Color anterior | Ratio | Color corregido | Ratio | AA (4.5:1) |
|----------|---------------|-------|-----------------|-------|------------|
| Botón de opción del quiz | `#5eb3ce` | 2.38:1 | `#2e7e98` | 4.61:1 | Cumple |
| Botón de respuesta correcta | `#3fbf3f` | 2.40:1 | `#2c862c` | 4.61:1 | Cumple |
| Botón de respuesta incorrecta | `#ef3b52` | 3.88:1 | `#c2183a` | 4.53:1 | Cumple |
| Acento primario sobre papel | `#ff8b5e` | 2.14:1 | `#d83c00` | 4.60:1 | Cumple |
| Texto principal sobre papel | `#3a2e26` | 12.21:1 | sin cambio | 12.21:1 | Cumple |
| Texto suave sobre papel | `#6b5a4c` | 6.11:1 | sin cambio | 6.11:1 | Cumple |

> Los tonos claros originales se conservaron como `--primary-soft` y
> `--secondary-soft` para usos **decorativos**, donde nunca hay texto encima.

La relación de contraste se calcula con la fórmula del W3C:

```
        L_claro + 0.05
ratio = ---------------          L = 0.2126·R + 0.7152·G + 0.0722·B
        L_oscuro + 0.05              (canales linealizados)
```

Está implementada y verificada en `test_la_formula_de_contraste_es_correcta`,
que la contrasta contra el valor conocido de 21:1 entre negro y blanco.

---

## 3. Correcciones aplicadas

| Problema detectado | Criterio | Corrección |
|--------------------|----------|------------|
| La zona de carga era un `div` con `onClick`: imposible de usar sin ratón | 2.1.1 | Se le dio `role="button"`, `tabIndex`, y manejo de Enter/Espacio |
| El libro solo se pasaba arrastrando la esquina con el ratón | 2.1.1 | Flechas del teclado y barra de navegación con botones reales |
| No se sabía en qué página se estaba ni cuántas faltaban | 3.2.3 | Indicador "Página N de 8" con el nombre de la sección |
| El acierto/error se comunicaba solo con verde y rojo | 1.4.1 | Se añadió una etiqueta de texto bajo el nombre del animal |
| Los resultados no se anunciaban a lectores de pantalla | 4.1.3 | Regiones `aria-live="polite"` en identificar, quiz y navegación |
| No existía ningún estilo de foco | 2.4.7 | Regla `:focus-visible` global con contorno de 4 px |
| `body { overflow: hidden }` recortaba el contenido en pantallas bajas | 1.4.10 | Se habilitó desplazamiento vertical |
| El título de la pestaña decía solo "ETS" | 2.4.2 | Título descriptivo del sistema |
| El campo de archivo oculto duplicaba una parada de tabulación | 2.4.3 | Se sacó del recorrido con `tabIndex={-1}` y `aria-hidden` |

---

## 4. No conformidades conocidas

Se declaran de forma explícita, porque una evaluación honesta vale más que una
tabla en la que todo aparece en verde:

1. **1.4.4 / 1.4.10 (parciales).** El libro se dibuja con un tamaño fijo de
   460 × 630 px por página, impuesto por la metáfora de libro y por la
   biblioteca de volteo. El contenido ya no se recorta —hay desplazamiento
   vertical— pero no se reorganiza en una sola columna a 320 px de ancho.
   *Mitigación:* el sistema está pensado para el pizarrón o la computadora del
   aula, no para teléfono. *Corrección futura:* una vista alternativa en
   columna que se active por consulta de medios.

2. **Sin evaluación con tecnología de asistencia real.** Las pruebas se hicieron
   con teclado y revisión de código, no con un lector de pantalla comercial
   (NVDA o JAWS) ni con usuarios con discapacidad. Las marcas ARIA están
   correctamente puestas, pero no verificadas en campo.

3. **La síntesis de voz depende del navegador.** Se usa la Web Speech API: si el
   sistema operativo no tiene instalada una voz en español, el nombre no se
   pronuncia. Es una degradación elegante —el nombre siempre aparece escrito—
   pero no está bajo control de la aplicación.

---

## 5. Cómo reproducir la evaluación

```bash
cd backend
.venv\Scripts\python.exe -m pytest tests/test_accesibilidad.py -v
```

Las 21 pruebas verifican contraste, operabilidad con teclado, textos
alternativos, regiones vivas, foco visible y tamaño de los controles.

**Recorrido manual con teclado** (para hacerlo frente al evaluador):

1. Cargar la página y pulsar `Tab`: el foco entra a la zona de carga con un
   contorno claramente visible.
2. Pulsar `Enter`: se abre el selector de archivos sin tocar el ratón.
3. Pulsar `→` y `←`: el libro pasa páginas.
4. Seguir tabulando: se llega a Anterior, Siguiente, Identificar y Jugar.
5. En una pregunta del quiz, tabular hasta una opción y pulsar `Enter`: la
   respuesta se marca con color **y** con texto.
