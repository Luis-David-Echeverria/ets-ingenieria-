# Usabilidad — Criterios, heurísticas y medición

La usabilidad se evalúa contra tres marcos de referencia reconocidos, no contra
opiniones sobre el diseño:

| Marco | Qué aporta |
|-------|-----------|
| **ISO 9241-11** | Define usabilidad como eficacia, eficiencia y satisfacción en un contexto de uso determinado. Da las tres métricas que hay que medir |
| **Heurísticas de Nielsen (10)** | Lista de comprobación para la evaluación experta del diseño |
| **SUS — System Usability Scale** | Cuestionario estandarizado de 10 reactivos que produce un puntaje comparable de 0 a 100 |

---

## 1. Contexto de uso (ISO 9241-11)

Definir el contexto es obligatorio: un sistema no es usable en abstracto, sino
usable **para alguien, haciendo algo, en algún lugar**.

| Elemento | Definición |
|----------|-----------|
| **Usuarios** | Niños de primaria (6 a 11 años), lectura en desarrollo, poca precisión motriz fina. Profesores de primaria como acompañantes |
| **Tareas** | Identificar un animal a partir de una foto; jugar una ronda de adivinanza |
| **Equipo** | Computadora del aula o proyector, navegador de escritorio, con bocinas |
| **Entorno** | Salón de clases, actividad grupal guiada por el profesor, con ruido de fondo |

---

## 2. Métricas de usabilidad

Las tres dimensiones de ISO 9241-11, operacionalizadas para este sistema:

| Dimensión | Métrica | Cómo se mide | Criterio de aceptación |
|-----------|---------|--------------|------------------------|
| **Eficacia** | Tasa de éxito de la tarea | Tareas completadas sin ayuda ÷ tareas intentadas | ≥ 90 % |
| **Eficacia** | Tasa de error | Acciones equivocadas por tarea | ≤ 1 por tarea |
| **Eficiencia** | Tiempo en tarea | Cronómetro desde el inicio hasta el resultado | Identificar ≤ 30 s |
| **Eficiencia** | Número de acciones | Clics o pulsaciones hasta completar | Identificar ≤ 3 |
| **Eficiencia** | Respuesta del sistema | Percentil 95 de `/predict` | Menos de 3 segundos |
| **Satisfacción** | Puntaje SUS | Cuestionario de 10 reactivos | ≥ 68 (promedio de la industria) |

> La métrica de respuesta del sistema ya está medida automáticamente en
> `backend/tests/test_rendimiento.py`. Las demás requieren sesiones con
> usuarios reales (ver sección 5).

---

## 3. Evaluación heurística (Nielsen)

Revisión experta de las 10 heurísticas. Se documenta el estado **después** de
las correcciones de esta iteración, y lo que había antes.

| # | Heurística | Estado | Cómo se atiende / qué se corrigió |
|---|-----------|--------|-----------------------------------|
| 1 | **Visibilidad del estado del sistema** | Corregido | Antes no se sabía en qué página se estaba. Ahora hay un indicador "Página N de 8" con el nombre de la sección. Al analizar se muestra "Pensando…", y el resultado incluye el porcentaje de seguridad |
| 2 | **Correspondencia con el mundo real** | Cumple | Metáfora de cuento infantil: páginas, portada, estrellas. Lenguaje dirigido al niño ("¿Cómo se llama este animal?"), sin jerga técnica |
| 3 | **Control y libertad del usuario** | Corregido | Antes solo se avanzaba arrastrando la esquina. Ahora hay Anterior/Siguiente, saltos directos a Identificar y Jugar, flechas del teclado, y se puede cambiar de foto en cualquier momento |
| 4 | **Consistencia y estándares** | Cumple | Los botones se ven y se comportan igual en todo el libro; los colores tienen significado fijo (verde acierto, rojo error, azul acción) |
| 5 | **Prevención de errores** | Cumple | El selector solo acepta `image/*`; el tamaño se valida antes de enviar; en el quiz los botones se deshabilitan tras responder para evitar el doble clic |
| 6 | **Reconocer antes que recordar** | Corregido | El quiz ahora muestra **la foto real del animal** junto a los tres nombres: el niño reconoce, no recuerda. Antes mostraba un pictograma |
| 7 | **Flexibilidad y eficiencia** | Cumple | Tres formas de cargar una foto: clic, arrastrar y soltar, o teclado. Enlace directo a una página con `?pagina=N` para que el profesor abra la sección que quiera |
| 8 | **Diseño estético y minimalista** | Cumple | Una sola tarea por página; sin menús anidados ni configuración visible para el niño |
| 9 | **Ayuda a reconocer y recuperarse de errores** | Cumple | Mensajes en lenguaje natural y positivo: "Eso no es una foto, elige una imagen", "No pude reconocer al animal. Prueba con otra foto más clara". Nunca se muestra un código de error |
| 10 | **Ayuda y documentación** | Parcial | El sistema se explica solo, pero no hay una página de ayuda dentro de la aplicación. Existe `INSTRUCCIONES.txt` para el profesor |

### Problemas encontrados y su severidad

Escala de severidad de Nielsen: 0 = no es problema, 1 = cosmético,
2 = menor, 3 = mayor, 4 = catástrofe.

| Problema detectado | Heurística | Severidad | Estado |
|--------------------|-----------|-----------|--------|
| El quiz mostraba un dibujo, no una foto: el niño no aprendía a reconocer animales reales | Reconocer antes que recordar | **4** | Corregido |
| Solo se podía navegar arrastrando con el ratón | Control y libertad | **4** | Corregido |
| No había forma de saber la posición dentro del libro | Visibilidad del estado | **3** | Corregido |
| Acierto y error se distinguían únicamente por color | Consistencia y estándares | **3** | Corregido |
| El contenido se recortaba en pantallas de poca altura | Visibilidad del estado | **3** | Corregido |
| No existía indicador de foco al navegar con teclado | Visibilidad del estado | **3** | Corregido |
| No hay página de ayuda dentro de la aplicación | Ayuda y documentación | **1** | Abierto |
| El libro no se reorganiza en pantallas angostas | Flexibilidad y eficiencia | **2** | Abierto |

---

## 4. Cuestionario SUS

Instrumento estándar de John Brooke (1986), adaptado al español y al contexto
escolar. Se responde en escala de 1 (Totalmente en desacuerdo) a 5 (Totalmente
de acuerdo). Los reactivos alternan intencionalmente entre positivos y
negativos para detectar respuestas automáticas.

| # | Reactivo | Sentido |
|---|----------|---------|
| 1 | Me gustaría usar este sistema con frecuencia en clase | Positivo |
| 2 | Me pareció innecesariamente complicado | Negativo |
| 3 | Me pareció fácil de usar | Positivo |
| 4 | Necesitaría apoyo técnico para poder usarlo | Negativo |
| 5 | Las funciones del sistema están bien integradas | Positivo |
| 6 | Hay demasiada inconsistencia en el sistema | Negativo |
| 7 | Creo que la mayoría aprendería a usarlo muy rápido | Positivo |
| 8 | Me pareció muy incómodo de usar | Negativo |
| 9 | Me sentí muy seguro usando el sistema | Positivo |
| 10 | Necesité aprender muchas cosas antes de poder usarlo | Negativo |

### Cálculo del puntaje

```
Reactivos impares (1,3,5,7,9):  aporte = respuesta - 1
Reactivos pares  (2,4,6,8,10):  aporte = 5 - respuesta

SUS = (suma de los 10 aportes) x 2.5        ->  rango 0 a 100
```

### Interpretación (Bangor, Kortum y Miller, 2009)

| Puntaje | Adjetivo | Percentil aproximado |
|---------|----------|----------------------|
| 85 – 100 | Excelente | Top 10 % |
| 72 – 84 | Bueno | Top 30 % |
| **68** | **Promedio de la industria** | Percentil 50 |
| 51 – 67 | Aceptable, con problemas | Bajo el promedio |
| < 51 | No aceptable | Requiere rediseño |

> **Importante:** el SUS mide *satisfacción percibida*, no eficacia. Un sistema
> puede tener SUS alto y aun así fallar tareas. Por eso se reporta junto con las
> métricas de eficacia y eficiencia, nunca solo.

---

## 5. Protocolo de la prueba de usabilidad

Para que los números de la sección 2 tengan valor, deben obtenerse con este
procedimiento. **Con 5 participantes se detecta cerca del 85 % de los problemas
de usabilidad** (Nielsen y Landauer, 1993); no hace falta una muestra grande.

**Participantes:** 5 personas. Idealmente niños de primaria; en su defecto,
adultos sin conocimiento previo del sistema, a quienes se pide actuar como
usuarios nuevos. Se registra edad y experiencia previa con computadoras.

**Tareas a solicitar** (sin explicar cómo hacerlas):

| Tarea | Éxito significa |
|-------|-----------------|
| "Averigua qué animal es el de esta foto" | Carga la imagen y ve el nombre |
| "Haz que el sistema vuelva a decir el nombre en voz alta" | Activa el resultado otra vez |
| "Ve a la sección de juego" | Llega a la primera pregunta |
| "Contesta una pregunta del quiz" | Elige una opción y ve la retroalimentación |
| "Regresa a identificar una foto" | Vuelve a la sección de identificar |

**Qué se registra por participante y tarea:** si la completó sin ayuda,
segundos empleados, número de clics, y los comentarios espontáneos.

**Al terminar:** aplicar el cuestionario SUS de la sección 4.

**Regla del facilitador:** no se guía ni se corrige durante la tarea. Si el
participante se atora más de 2 minutos, se anota como fallida y se avanza.

### Registro de resultados

Esta tabla debe llenarse con datos reales de la sesión. **No se reportan
resultados que no se hayan medido.**

| Participante | Edad | Identificar | Repetir voz | Ir al juego | Contestar | Volver | Tiempo identificar (s) | SUS |
|--------------|------|-------------|-------------|-------------|-----------|--------|------------------------:|----:|
| 1 | | | | | | | | |
| 2 | | | | | | | | |
| 3 | | | | | | | | |
| 4 | | | | | | | | |
| 5 | | | | | | | | |
| **Resumen** | | | | | | | **media** | **media** |

Para calcular el puntaje una vez capturadas las respuestas:

```bash
cd backend
.venv\Scripts\python.exe calcular_sus.py
```
