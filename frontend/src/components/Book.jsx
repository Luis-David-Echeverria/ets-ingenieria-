// Libro lineal fijo: portada, identificar+invitacion, preguntas de quiz, contraportada

import { useCallback, useEffect, useRef, useState } from "react"
import HTMLFlipBook from "react-pageflip"
import { QUIZ_ROUNDS } from "../config.js"
import Page from "./Page.jsx"
import BookCover from "./BookCover.jsx"
import BookNav from "./BookNav.jsx"
import Decorations from "./Decorations.jsx"
import { IdentifyRight } from "../sheets/IdentifySheet.jsx"
import { useQuizGame } from "../hooks/useQuizGame.js"
import QuizPage from "../sheets/QuizSheet.jsx"
import CreditsSheet from "../sheets/CreditsSheet.jsx"

// Nombre de cada pagina, para el indicador de posicion
const PAGE_LABELS = [
  "Portada",
  "Identificar un animal",
  "A jugar",
  ...Array.from({ length: QUIZ_ROUNDS }, (_, i) => `Pregunta ${i + 1}`),
  "Fin del cuento",
]

// Permitir abrir el libro directo en una pagina (?pagina=3)
function paginaInicial() {
  const pedida = Number(new URLSearchParams(window.location.search).get("pagina"))
  if (!Number.isInteger(pedida) || pedida < 0 || pedida >= PAGE_LABELS.length) return 0
  return pedida
}

export default function Book() {
  const bookRef = useRef(null)
  const inicial = useRef(paginaInicial())
  const lastPage = useRef(inicial.current)
  const [page, setPage] = useState(inicial.current)
  const game = useQuizGame()

  // Al volver a la portada regenerar el quiz con nuevas preguntas
  const handleFlip = useCallback(
    (e) => {
      const actual = e.data
      const came = lastPage.current
      lastPage.current = actual
      setPage(actual)
      if (actual === 0 && came > 0) game.reset()
    },
    [game]
  )

  // Acceso a la API imperativa del flipbook
  const api = useCallback(() => bookRef.current?.pageFlip?.(), [])

  const irA = useCallback((indice) => api()?.flip(indice), [api])
  const siguiente = useCallback(() => api()?.flipNext(), [api])
  const anterior = useCallback(() => api()?.flipPrev(), [api])

  // Flechas del teclado para pasar paginas (WCAG 2.1.1 Nivel A)
  useEffect(() => {
    function alPresionar(e) {
      // No interferir mientras se escribe en un campo
      if (e.target.matches("input, textarea, select")) return
      if (e.key === "ArrowRight") siguiente()
      else if (e.key === "ArrowLeft") anterior()
    }
    window.addEventListener("keydown", alPresionar)
    return () => window.removeEventListener("keydown", alPresionar)
  }, [siguiente, anterior])

  // Construir las paginas de quiz (una por pregunta), como hijos planos.
  // Identificar e invitacion son las paginas 1 y 2; el quiz sigue desde la 3.
  const quizPages = []
  for (let round = 1; round <= QUIZ_ROUNDS; round++) {
    const question = game.questions[round - 1]
    const answer = game.answers[round]
    quizPages.push(
      <QuizPage
        key={`q-${round}`}
        round={round}
        question={question}
        answer={answer}
        onChoose={game.choose}
        pageNumber={2 + round}
      />
    )
  }

  return (
    <div className="book-stage">
      <HTMLFlipBook
        ref={bookRef}
        className="flip-book"
        width={460}
        height={630}
        size="fixed"
        startPage={inicial.current}
        showCover={true}
        drawShadow={true}
        maxShadowOpacity={0.6}
        flippingTime={800}
        showPageCorners={false}
        useMouseEvents={true}
        clickEventForward={false}
        disableFlipByClick={true}
        mobileScrollSupport={true}
        onFlip={handleFlip}
      >
        {/* Portada */}
        <BookCover variant="front" image="/Portada.png" />

        {/* Spread Identificar (izq) + invitacion al quiz (der) */}
        <Page side="left" title="Identificar" number={1}>
          <IdentifyRight />
        </Page>
        <Page side="right" number={2}>
          <Decorations />
          <div className="invite">
            <h2 className="invite__title">¡A jugar!</h2>
            <p className="invite__text">
              Pasa la página y adivina quién se esconde. ¿Podrás reconocer a todos
              los animales del cuento?
            </p>
          </div>
        </Page>

        {/* Quiz: una pregunta por spread */}
        {quizPages}

        {/* Contraportada con estrellas y creditos */}
        <BookCover variant="back">
          <CreditsSheet score={game.score} played={game.played} />
        </BookCover>
      </HTMLFlipBook>

      <BookNav
        page={page}
        labels={PAGE_LABELS}
        onPrev={anterior}
        onNext={siguiente}
        onGo={irA}
      />
    </div>
  )
}
