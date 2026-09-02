# Diagrama y Documentación de Casos de Uso

Actores del sistema: el **Niño** (usuario principal) y el **Profesor**
(guía y supervisor). Ambos pueden operar todas las funciones; el profesor
típicamente acompaña y verifica.

```mermaid
graph LR
    Nino([Niño])
    Profesor([Profesor])

    subgraph Sistema["ETS Especial"]
        UC1((Navegar<br/>por el libro))
        UC2((Identificar animal<br/>por foto))
        UC3((Escuchar el nombre<br/>en voz alta))
        UC4((Jugar una ronda<br/>de quiz))
        UC5((Responder pregunta<br/>de opción múltiple))
        UC6((Ver resultado<br/>y estrellas))
        UC7((Consultar<br/>créditos))
        UC8((Operar con<br/>teclado))
    end

    Nino --- UC1
    Nino --- UC2
    Nino --- UC4
    Nino --- UC5
    Nino --- UC6
    Profesor --- UC1
    Profesor --- UC2
    Profesor --- UC7
    Profesor --- UC8

    UC2 -.->|include| UC3
    UC5 -.->|include| UC3
    UC4 -.->|include| UC5
    UC5 -.->|extend| UC6
    UC1 -.->|extend| UC8
```

## Resumen

| Caso de uso | Actor principal | Pantalla asociada |
|-------------|-----------------|-------------------|
| Navegar por el libro | Niño, Profesor | `portada.png` |
| Identificar animal por foto | Niño, Profesor | `identificar.png`, `identificado.png` |
| Escuchar el nombre en voz alta | Niño | `identificado.png` |
| Jugar una ronda de quiz | Niño | `quiz-neutral.png` |
| Responder una pregunta | Niño | `quiz-correcto.png`, `quiz-incorrecto.png` |
| Ver el resultado y las estrellas | Niño | `contraportada.png` |
| Consultar los créditos | Profesor | `contraportada.png` |
| Operar el sistema con teclado | Profesor, Niño | `identificar-foco-teclado.png` |

**Relaciones entre casos de uso**

- *include*: identificar un animal y responder una pregunta **siempre** invocan
  a escuchar el nombre en voz alta. Es la razón pedagógica del sistema: asociar
  imagen, palabra escrita y sonido.
- *extend*: responder una pregunta se **extiende** hacia ver el resultado y las
  estrellas solo cuando se contesta la última pregunta de la ronda.
- *extend*: navegar por el libro se **extiende** hacia operar el sistema con
  teclado cuando el usuario prefiere el teclado al ratón.

---

## Navegar por el libro

| Campo | Contenido |
|-------|-----------|
| **Actor principal** | Niño, Profesor |
| **Precondición** | La aplicación está cargada en el navegador |
| **Postcondición** | Se muestra la página solicitada y el indicador refleja la posición |
| **Pantalla** | `portada.png` |

**Trayectoria principal**

1. El sistema muestra la portada del libro y la barra de navegación.
2. El usuario pulsa **Siguiente**.
3. El sistema anima el volteo de página.
4. El sistema actualiza el indicador con el nombre de la sección y la posición
   ("Página 1 de 8").
5. El sistema anuncia la nueva posición a los lectores de pantalla.

**Trayectorias alternativas**

- **Retroceder.** En el paso 2 el usuario pulsa **Anterior**; el sistema
  voltea hacia atrás. Si ya está en la portada, el botón se muestra
  deshabilitado.
- **Salto directo.** En el paso 2 el usuario pulsa **Identificar** o
  **Jugar**; el sistema salta directamente a esa sección y la marca como actual.
- **Arrastre.** El usuario arrastra la esquina de la página con el ratón;
  el efecto es equivalente al del paso 3.
- **Enlace directo.** El usuario abre la aplicación con `?pagina=N`; el
  sistema abre el libro directamente en esa página. Lo usa el profesor para ir
  a una sección sin recorrer el libro.
- **Regreso a la portada.** Si el usuario vuelve a la portada tras haber
  jugado, el sistema descarta la ronda y prepara preguntas nuevas.

**Excepciones**

- **Página fuera de rango.** Si `?pagina=N` recibe un valor inválido o
  fuera de rango, el sistema abre la portada sin mostrar error.

**Puntos de extensión**

- *Navegación por teclado* (paso 2): se extiende hacia **Operar el sistema con teclado**.

---

## Identificar animal por foto

| Campo | Contenido |
|-------|-----------|
| **Actor principal** | Niño, Profesor |
| **Precondición** | El modelo está cargado (`/health` reporta `model_ready`) |
| **Postcondición** | Se muestra la especie con su porcentaje de seguridad y se pronuncia su nombre |
| **Pantalla** | `identificar.png` (inicial), `identificado.png` (resultado) |

**Trayectoria principal**

1. El usuario abre la sección Identificar.
2. El sistema muestra la zona de carga con la indicación "Toca aquí para elegir
   una foto".
3. El usuario selecciona una imagen desde su dispositivo.
4. El sistema valida el tipo y el tamaño del archivo.
5. El sistema muestra la vista previa y el mensaje "Pensando…".
6. El sistema envía la imagen al servidor.
7. El servidor redimensiona la imagen a 224×224 y la normaliza.
8. El modelo clasifica la imagen y devuelve la especie y su confianza.
9. El sistema comprueba que la confianza sea mayor o igual a 0.85, el umbral de reconocimiento.
10. El sistema muestra el nombre de la especie, su icono y el porcentaje.
11. El sistema pronuncia el nombre en voz alta (*escuchar el nombre en voz alta*).

**Trayectorias alternativas**

- **Arrastrar y soltar.** En el paso 3 el usuario arrastra la imagen hasta
  el libro; el flujo continúa igual desde el paso 4.
- **Teclado.** El usuario enfoca la zona con `Tab` y la activa con `Enter`
  o `Espacio` (*operar el sistema con teclado*); se abre el mismo selector de archivos.
- **Confianza insuficiente.** Si en el paso 9 la confianza es menor a 0.85,
  el sistema muestra "No pude reconocer al animal. Prueba con otra foto más
  clara" y **no** pronuncia ningún nombre. Pantalla `no-identificado.png`.
- **Cambiar de foto.** El usuario vuelve a activar la zona de carga en
  cualquier momento; el resultado anterior se descarta y se reinicia el flujo.

**Excepciones**

- **Archivo que no es imagen.** El cliente detecta un tipo distinto de
  `image/*` y muestra "Eso no es una foto, elige una imagen". El servidor
  rechaza con HTTP 400 si la petición llega de todos modos.
- **Imagen demasiado grande.** Si supera 10 MB, el cliente avisa "La foto
  es muy grande (máximo 10 MB)"; el servidor responde HTTP 413.
- **Archivo vacío o corrupto.** El servidor responde HTTP 400 y la interfaz
  muestra el mensaje de error.
- **Servidor no disponible.** El sistema muestra "No pude analizar la foto.
  Intenta de nuevo" y permanece operable.
- **Modelo no cargado.** El servidor responde HTTP 503.

**Puntos de extensión**

- *Anuncio del resultado* (paso 11): se extiende hacia **Escuchar el nombre en voz alta**.

---

## Escuchar el nombre en voz alta

| Campo | Contenido |
|-------|-----------|
| **Actor principal** | Niño |
| **Precondición** | Existe un resultado reconocido, o una pregunta ya respondida |
| **Postcondición** | El navegador pronuncia el nombre de la especie en español |
| **Pantalla** | `identificado.png` |

**Trayectoria principal**

1. El sistema obtiene el nombre de la especie a pronunciar.
2. El sistema solicita la síntesis de voz al navegador, en español.
3. El navegador reproduce el nombre por las bocinas.

**Trayectorias alternativas**

- **Repetición a petición.** El usuario activa el resultado mostrado; el
  sistema vuelve a pronunciar el nombre. Puede repetirse cuantas veces quiera.

**Excepciones**

- **Sin voz en español.** Si el sistema operativo no tiene instalada una
  voz en español, no se reproduce audio. El nombre permanece escrito en
  pantalla, de modo que la función principal no se pierde.
- **Audio bloqueado.** Si el navegador bloquea la reproducción automática,
  el usuario puede activar el resultado manualmente para escucharlo.

---

## Jugar una ronda de quiz

| Campo | Contenido |
|-------|-----------|
| **Actor principal** | Niño |
| **Precondición** | El banco de imágenes está disponible (`/health` reporta `quiz_ready`) |
| **Postcondición** | Se presenta una ronda de 6 preguntas, sin especies repetidas |
| **Pantalla** | `quiz-neutral.png` |

**Trayectoria principal**

1. El usuario entra a la sección de juego.
2. El sistema solicita una ronda al servidor.
3. El servidor elige 6 especies mediante muestreo sin reemplazo, de modo que ninguna se repite.
4. Para cada especie, el servidor toma una foto real del banco y arma dos
   distractores de otras especies.
5. El servidor guarda las respuestas correctas y devuelve las preguntas **sin**
   revelar cuál es la correcta.
6. El sistema muestra la primera pregunta: la foto y tres nombres.

**Trayectorias alternativas**

- **Ronda nueva.** Si el usuario regresa a la portada y vuelve a entrar, el
  sistema descarta la ronda anterior y solicita una nueva, con otro
  identificador y otras preguntas.

**Excepciones**

- **Banco no disponible.** Si faltan las imágenes del quiz, el servidor
  responde HTTP 503 y la interfaz muestra "No pude preparar el juego. Revisa que
  el servidor esté encendido".

**Puntos de extensión**

- *Presentación de la pregunta* (paso 6): se extiende hacia **Responder una pregunta**.

---

## Responder una pregunta

| Campo | Contenido |
|-------|-----------|
| **Actor principal** | Niño |
| **Precondición** | Hay una pregunta mostrada y aún sin responder |
| **Postcondición** | La respuesta queda registrada y se muestra la retroalimentación |
| **Pantalla** | `quiz-correcto.png`, `quiz-incorrecto.png` |

**Trayectoria principal**

1. El sistema muestra la foto del animal y la pregunta "¿Cómo se llama este
   animal?".
2. El niño elige uno de los tres nombres.
3. El sistema envía al servidor el identificador de ronda, el de pregunta y la
   opción elegida.
4. El servidor compara la elección contra la respuesta que guardó.
5. El servidor devuelve si fue correcta y cuál era la respuesta.
6. El sistema pinta la opción correcta de verde y le añade la etiqueta
   "CORRECTA".
7. El sistema muestra "¡Correcto!" y deshabilita los tres botones.
8. El sistema pronuncia el nombre del animal (*escuchar el nombre en voz alta*).

**Trayectorias alternativas**

- **Respuesta incorrecta.** En el paso 6 el sistema pinta de rojo la opción
  elegida con la etiqueta "TU RESPUESTA", pinta de verde la correcta con la
  etiqueta "CORRECTA", y muestra "Es un/una ⟨especie⟩". El nombre correcto se
  pronuncia igual, para que el niño aprenda del error.
- **Selección con teclado.** El niño tabula hasta la opción y pulsa
  `Enter`; el flujo continúa desde el paso 3.
- **Pregunta ya respondida.** Si intenta responder de nuevo, el sistema
  ignora la acción: los botones quedan deshabilitados tras la primera respuesta.

**Excepciones**

- **Ronda expirada.** Si el servidor ya no conserva la ronda, responde
  HTTP 404 y el sistema muestra "No pude revisar tu respuesta. Intenta de nuevo".
- **Especie desconocida.** Una opción fuera del catálogo se rechaza con
  HTTP 400.

**Puntos de extensión**

- *Última pregunta de la ronda* (paso 7): se extiende hacia **Ver el resultado y las estrellas**.

---

## Ver el resultado y las estrellas

| Campo | Contenido |
|-------|-----------|
| **Actor principal** | Niño |
| **Precondición** | Se respondió al menos una pregunta de la ronda |
| **Postcondición** | Se muestra el puntaje obtenido |
| **Pantalla** | `contraportada.png` |

**Trayectoria principal**

1. El niño llega a la última página del libro.
2. El sistema cuenta las respuestas correctas de la ronda.
3. El sistema muestra las estrellas ganadas y el marcador "X de 6".

**Trayectorias alternativas**

- **Sin jugar.** Si el niño llega al final sin responder nada, el sistema
  muestra la contraportada con los créditos, sin marcador.
- **Volver a jugar.** Al regresar a la portada, el marcador se reinicia y
  se prepara una ronda nueva (*jugar una ronda de quiz*).

---

## Consultar los créditos

| Campo | Contenido |
|-------|-----------|
| **Actor principal** | Profesor |
| **Precondición** | Ninguna |
| **Postcondición** | Se muestran los datos de autoría del trabajo |
| **Pantalla** | `contraportada.png` |

**Trayectoria principal**

1. El profesor navega hasta la contraportada.
2. El sistema muestra el nombre del alumno y su boleta.

**Trayectorias alternativas**

- **Acceso directo.** El profesor abre la aplicación con `?pagina=9` y
  llega directamente a los créditos.

---

## Operar el sistema con teclado

| Campo | Contenido |
|-------|-----------|
| **Actor principal** | Profesor, Niño con dificultad motriz |
| **Precondición** | La aplicación está cargada |
| **Postcondición** | Toda función del sistema se completó sin usar el ratón |
| **Pantalla** | `identificar-foco-teclado.png` |

**Trayectoria principal**

1. El usuario pulsa `Tab`.
2. El sistema mueve el foco al primer control y dibuja un contorno de 4 px
   claramente visible.
3. El usuario pulsa `→` o `←` para pasar páginas.
4. El usuario continúa tabulando hasta Anterior, Siguiente, Identificar o Jugar.
5. El usuario pulsa `Enter` para activar el control enfocado.
6. El sistema anuncia cada cambio de estado a los lectores de pantalla mediante
   regiones `aria-live`.

**Trayectorias alternativas**

- **Cargar foto sin ratón.** El usuario tabula hasta la zona de carga y
  pulsa `Enter` o `Espacio`; se abre el selector de archivos del sistema
  operativo (*identificar animal por foto*).
- **Responder sin ratón.** El usuario tabula hasta una opción del quiz y
  pulsa `Enter` (*responder una pregunta*).

**Excepciones**

- **Foco dentro de un campo de texto.** Las flechas no pasan página
  mientras el foco está en un campo editable, para no interferir con la
  escritura.

---

## Pantallas del sistema

Todas las capturas se generan de forma automatizada recorriendo la aplicación
real, de modo que siempre corresponden a la versión vigente del sistema:

```bash
cd backend
.venv\Scripts\python.exe capturar_pantallas.py
```

| Pantalla | Archivo | Caso de uso | Qué documenta |
|----------|---------|-------------|---------------|
| Portada | `portada.png` | Navegar por el libro | Estado inicial y barra de navegación con el indicador de posición |
| Identificar | `identificar.png` | Identificar animal por foto | Zona de carga en su estado inicial |
| Foco de teclado | `identificar-foco-teclado.png` | Operar el sistema con teclado | Contorno de foco visible tras pulsar `Tab` |
| Animal reconocido | `identificado.png` | Identificar animal por foto, Escuchar el nombre en voz alta | Especie, icono y porcentaje de seguridad |
| Animal no reconocido | `no-identificado.png` | Identificar animal por foto A3 | Mensaje cuando la confianza queda bajo 0.85 |
| Pregunta sin responder | `quiz-neutral.png` | Jugar una ronda de quiz, Responder una pregunta | Foto real del animal y las tres opciones |
| Respuesta correcta | `quiz-correcto.png` | Responder una pregunta | Verde más la etiqueta "CORRECTA" |
| Respuesta incorrecta | `quiz-incorrecto.png` | Responder una pregunta A1 | Rojo en la elegida, verde en la correcta, ambas rotuladas |
| Contraportada | `contraportada.png` | Ver el resultado y las estrellas, Consultar los créditos | Puntaje en estrellas y créditos del autor |
