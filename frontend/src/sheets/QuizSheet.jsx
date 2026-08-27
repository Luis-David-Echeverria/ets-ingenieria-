// Quiz: cada pregunta en UNA sola pagina (foto real del animal + opciones)

import { forwardRef } from "react"
import Page from "../components/Page.jsx"

// Una pregunta completa en una sola pagina
const QuizPage = forwardRef(function QuizPage(
  { round, question, answer, onChoose, pageNumber },
  ref
) {
  const answered = Boolean(answer)

  return (
    <Page ref={ref} side="right" number={pageNumber}>
      {!question ? (
        <p className="face-lead">Preparando...</p>
      ) : (
        <div className="quiz">
          {/* Foto real del animal a adivinar */}
          <img
            className="quiz-photo"
            src={question.imageUrl}
            alt="Animal por adivinar"
            width={200}
            height={200}
            draggable="false"
          />

          <p className="quiz__hint" role="status" aria-live="polite">
            {answered
              ? answer.correct
                ? "¡Correcto!"
                : `Es ${answer.answerArticle} ${answer.answerName}`
              : "¿Cómo se llama este animal?"}
          </p>

          {/* Opciones de nombre */}
          <div className="quiz-names">
            {question.options.map((option) => {
              let state = "idle"
              if (answered) {
                if (option.id === answer.answerId) state = "correct"
                else if (option.id === answer.chosen) state = "wrong"
              }
              // El color nunca va solo: se etiqueta el resultado con texto
              const marca =
                state === "correct" ? "Correcta" : state === "wrong" ? "Tu respuesta" : null
              return (
                <button
                  key={option.id}
                  type="button"
                  className={`name-btn name-btn--${state}`}
                  disabled={answered}
                  onClick={() => onChoose(round, option)}
                >
                  {option.name}
                  {marca && <span className="name-btn__mark">{marca}</span>}
                </button>
              )
            })}
          </div>
        </div>
      )}
    </Page>
  )
})

export default QuizPage
