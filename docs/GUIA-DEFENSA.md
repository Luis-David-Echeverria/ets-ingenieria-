# Guía de defensa — preguntas probables y cómo responderlas

Material de repaso para la presentación. Cada respuesta apunta a evidencia que
puedes mostrar en pantalla en ese momento.

---

## Lo primero que conviene hacer

Antes de que pregunte nada, corre esto delante de ella:

```bash
cd backend
.venv\Scripts\python.exe -m pytest -v
```

81 pruebas en unos 3 segundos. Cambia por completo el tono de la revisión:
deja de ser "dime si probaste" y pasa a "ya lo probé, aquí está".

---

## Sobre métricas

**"¿Cuál es la exactitud de tu modelo?"**

94.84 % sobre el **conjunto de prueba**. Es importante la palabra: no es
validación, es prueba. Son 2,618 imágenes que el modelo nunca vio, ni para
entrenar ni para decidir cuándo parar.

**"¿Cómo dividiste tus datos?"**

En tres conjuntos disjuntos: 80 % entrenamiento (20,944 imágenes), 10 %
validación (2,617) y 10 % prueba (2,618). La validación sirvió para observar el
avance entre épocas; la prueba no se tocó nunca. El reparto usa semillas fijas
(123 y 456), así que es reproducible: si vuelve a correr `evaluate.py` obtiene
exactamente los mismos conjuntos.

**"¿Cómo sabes que no está sobreajustado?"**

Por la brecha entre entrenamiento y prueba: 94.97 % contra 94.84 %, o sea
**0.12 puntos porcentuales**. Si estuviera memorizando, el entrenamiento saldría
muy por encima. Además hice pruebas de robustez: al desenfocar, girar, cambiar
el brillo o quitar el color, la exactitud se sostiene entre 89 % y 93 %. Eso
indica que reconoce la forma del animal, no artefactos del dataset.

**"Explícame precisión, sensibilidad y especificidad."**

- **Precisión:** de todos los que predije como "perro", cuántos eran perro
  de verdad. `VP / (VP + FP)`. Mide cuánto me puedo fiar cuando dice algo.
- **Sensibilidad (recall):** de todos los perros que había, cuántos encontré.
  `VP / (VP + FN)`. Mide cuántos se me escapan.
- **Especificidad:** de todos los que NO son perro, cuántos descarté bien.
  `VN / (VN + FP)`.

En este modelo, macro: precisión 0.951, sensibilidad 0.935, especificidad 0.994.

**"¿Por qué reportas macro y ponderado?"**

Porque el dataset está desbalanceado: va de 1,446 imágenes de elefante a 4,863
de perro. El **ponderado** pesa cada clase según cuántas imágenes tiene, así que
las clases grandes dominan el resultado. El **macro** trata a las 10 especies
por igual, así que castiga si a una clase pequeña le va mal. Uso el macro como
criterio porque es el más exigente.

**"¿Qué es el AUC?"**

Área bajo la curva ROC. La curva enfrenta sensibilidad contra falsos positivos
en todos los umbrales posibles, así que mide la capacidad de separar una clase
del resto **sin depender del umbral que yo elija**. 1.0 es perfecto, 0.5 es
azar. Aquí el macro es 0.9977.

**"¿Y el kappa?"**

Kappa de Cohen: concordancia corregida por azar. Con 10 clases, acertar por
casualidad es fácil de descartar, pero kappa lo formaliza. 0.9411, y por encima
de 0.80 se considera concordancia casi perfecta.

**"¿Cuál es el error más frecuente del modelo?"**

Confunde gato con perro: 22 imágenes del conjunto de prueba. Se ve en la matriz
de confusión. Tiene sentido, son las dos clases con más variedad de razas y
poses. Si ampliara el dataset, empezaría por ahí.

---

## Sobre pruebas

**"¿Qué pruebas hiciste?"**

Los cuatro niveles: unitarias (16), de integración (15), de sistema
(rendimiento y accesibilidad, 25) y de aceptación (reglas de negocio y valores
límite, 25). Total 81, todas automatizadas.

**"¿Qué técnicas usaste para diseñar los casos?"**

- **Particiones de equivalencia:** dividí las entradas de `/predict` en cinco
  clases —imagen válida, tipo MIME incorrecto, archivo vacío, bytes corruptos y
  tamaño excedido— y probé una de cada una en vez de probar al azar.
- **Análisis de valores límite:** el límite es 10 MB. Probé 10 MB − 1 byte,
  10 MB exactos y 10 MB + 1 byte. El primero rechazado por tamaño es el
  10 MB + 1, porque la comparación en el código es estricta.
- **Tabla de decisión** para el umbral de confianza de 0.85.
- **Caja blanca** en los módulos internos, **caja negra** en la API.

**"¿Cómo pruebas algo que es aleatorio?"**

Por muestreo repetido. Las reglas del quiz se verifican sobre 200 rondas
generadas, no sobre una sola ejecución. Una regla que depende del azar no se
demuestra con un caso.

**"¿Cómo sabes que cubriste todos los requerimientos?"**

Con la matriz de trazabilidad, en la sección 2 del documento de pruebas. Cada
RF, RNF y RN está ligado al caso de prueba concreto que lo verifica, por nombre.

---

## Sobre accesibilidad

**"¿Consideraste accesibilidad?"**

Sí, evalué contra **WCAG 2.1 nivel AA**. Hay 21 pruebas automatizadas y una
tabla de conformidad criterio por criterio en `06-accesibilidad.md`, incluidas
las no conformidades que sigo teniendo.

**"¿Qué encontraste?"**

Varias fallas reales, y las corregí:

- **1.4.3 Contraste.** Mis botones daban 2.38:1 con texto blanco, cuando AA
  exige 4.5:1. Recalculé la paleta bajando la luminosidad sin cambiar el tono:
  ahora dan 4.61:1.
- **2.1.1 Teclado.** El libro solo se pasaba arrastrando con el ratón y la zona
  de carga era un `div` con `onClick`, imposible de usar sin ratón. Agregué
  navegación con flechas, botones visibles, y rol y manejo de teclas en la zona
  de carga.
- **1.4.1 Uso del color.** El acierto y el error se distinguían solo por verde y
  rojo. Un niño daltónico no los diferenciaba. Ahora cada botón lleva además una
  etiqueta de texto: "CORRECTA" o "TU RESPUESTA".
- **4.1.3 Mensajes de estado.** El resultado no se anunciaba a lectores de
  pantalla. Lo puse en regiones `aria-live`.

**"¿Cómo mides el contraste?"**

Con la fórmula del W3C: `(L_claro + 0.05) / (L_oscuro + 0.05)`, donde L es la
luminancia relativa con los canales linealizados. Está implementada en las
pruebas, y hay un caso que la valida contra el valor conocido de 21:1 entre
negro y blanco.

**"¿Cumples todo?"**

No, y lo documenté. Los criterios 1.4.4 y 1.4.10 los cumplo parcialmente: el
libro tiene un tamaño fijo por página, así que no se reorganiza a 320 px de
ancho. Ya no se recorta el contenido, pero no re-fluye. Tampoco lo he probado
con un lector de pantalla comercial. Está en la sección de no conformidades.

---

## Sobre usabilidad

**"¿Qué criterios de usabilidad aplicaste?"**

Tres marcos: **ISO 9241-11**, que define usabilidad como eficacia, eficiencia y
satisfacción en un contexto de uso; las **10 heurísticas de Nielsen** para la
evaluación experta; y el **SUS** para medir satisfacción de forma comparable.

**"¿Qué es el SUS?"**

System Usability Scale, de Brooke. Diez reactivos en escala de 1 a 5, que
alternan entre positivos y negativos para detectar respuestas automáticas. Se
puntúa restando 1 a los impares y restando los pares de 5, se suma y se
multiplica por 2.5. Da de 0 a 100, y el promedio de la industria es 68.

**"¿Cuántos usuarios necesitas para una prueba de usabilidad?"**

Cinco. Nielsen y Landauer mostraron que con 5 participantes se detecta cerca del
85 % de los problemas de usabilidad; a partir de ahí el rendimiento cae mucho.

**"¿Qué problemas de usabilidad encontraste?"**

Ocho, con su severidad en la escala de Nielsen. Los dos de severidad 4 eran: que
el quiz mostraba un dibujo en vez de una foto real, y que solo se podía navegar
arrastrando con el ratón. Los dos están corregidos.

---

## Sobre el sistema

**"¿Por qué la respuesta correcta no viaja al navegador?"**

Porque si la mando, el servidor no está validando nada realmente: cualquiera
puede verla en las herramientas del navegador. Ahora el servidor genera la
ronda, guarda las respuestas y solo valida cuando el niño contesta. La regla de
negocio vive en el backend, no en la interfaz.

**"¿Cómo elegiste las fotos del quiz?"**

De forma automática: recorrí el dataset con el modelo ya entrenado y me quedé,
por especie, con las 12 imágenes que clasifica correctamente con mayor
confianza. Todas están por encima de 0.999. Así garantizo que sean nítidas y sin
ambigüedad, que es lo que necesita un niño que está aprendiendo.

**"¿Qué pasa si suben una foto que no es de un animal?"**

El umbral de confianza es 0.85. Si no lo supera, el sistema dice "No pude
reconocer al animal" y no pronuncia nada. Hay una prueba que sube ruido
aleatorio y verifica que efectivamente quede por debajo del umbral.

**"¿Qué tan rápido responde?"**

El percentil 95 de `/predict` es de unos 36 ms. El requisito era menos de 3
segundos, así que hay margen de unas 80 veces. Reporto percentiles y no promedio
porque el promedio esconde los casos lentos. La primera predicción sí tarda unos
segundos, porque carga el modelo en memoria.

---

## Si pregunta algo que no sabes

Di que no lo sabes y di qué harías para averiguarlo. Es mucho mejor que
inventar: si improvisas un término, la siguiente pregunta va a ser sobre ese
término.

Dos honestas que ya tienes preparadas, y conviene decirlas tú antes de que las
encuentre ella:

- Las sesiones de usabilidad con usuarios reales están diseñadas pero no
  ejecutadas: tengo el protocolo y el cuestionario listos, faltan los
  participantes.
- No he verificado con un lector de pantalla comercial; las marcas ARIA están
  puestas y probadas en código, pero no en campo.
