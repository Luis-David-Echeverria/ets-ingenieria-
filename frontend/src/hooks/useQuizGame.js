// Estado del juego de quiz: el servidor arma la ronda y valida las respuestas

import { useCallback, useEffect, useState } from "react"
import { useSpeech } from "./useSpeech.js"
import { getQuizRound, checkQuiz } from "../api/client.js"

export function useQuizGame() {
  const [roundId, setRoundId] = useState(null)
  const [questions, setQuestions] = useState([]) // pregunta por ronda
  const [answers, setAnswers] = useState({}) // { round: { chosen, correct, answerId, answerName } }
  const [error, setError] = useState(null)
  const { speak } = useSpeech()

  // Pedir una ronda nueva; el backend garantiza que no se repita especie
  const load = useCallback(async () => {
    setAnswers({})
    setQuestions([])
    setError(null)
    try {
      const round = await getQuizRound()
      setRoundId(round.roundId)
      setQuestions(round.questions)
    } catch {
      setError("No pude preparar el juego. Revisa que el servidor este encendido")
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  // Aciertos acumulados y si ya se contesto algo
  const score = Object.values(answers).filter((a) => a.correct).length
  const played = Object.keys(answers).length > 0

  // Responder una pregunta y decir el nombre del animal
  const choose = useCallback(
    async (round, option) => {
      if (answers[round]) return
      const question = questions[round - 1]
      if (!question) return
      try {
        const res = await checkQuiz(roundId, question.questionId, option.id)
        setAnswers((prev) => ({
          ...prev,
          [round]: {
            chosen: option.id,
            correct: res.correct,
            answerId: res.answerId,
            answerName: res.answer.name,
            answerArticle: res.answer.article,
          },
        }))
        speak(res.answer.name)
      } catch {
        setError("No pude revisar tu respuesta. Intenta de nuevo")
      }
    },
    [answers, questions, roundId, speak]
  )

  return { questions, answers, score, played, error, choose, reset: load }
}
