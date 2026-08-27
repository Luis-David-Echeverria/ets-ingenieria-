// Navegacion visible del libro: anterior, siguiente, indicador e ir directo

export default function BookNav({ page, labels, onPrev, onNext, onGo }) {
  const total = labels.length
  const enPrimera = page <= 0
  const enUltima = page >= total - 1

  // Numerar igual que las hojas impresas del libro (las tapas no llevan numero)
  const interiores = total - 2
  const posicion = enPrimera
    ? "Portada"
    : enUltima
      ? "Contraportada"
      : `Página ${page} de ${interiores}`

  return (
    <nav className="book-nav" aria-label="Navegación del libro">
      <button
        type="button"
        className="nav-btn"
        onClick={onPrev}
        disabled={enPrimera}
        aria-label="Página anterior"
      >
        Anterior
      </button>

      {/* Indicador de posicion: el nino y el profesor siempre saben donde estan */}
      <p className="book-nav__status" role="status" aria-live="polite">
        <span className="book-nav__label">{labels[page]}</span>
        <span className="book-nav__count">{posicion}</span>
      </p>

      <button
        type="button"
        className="nav-btn"
        onClick={onNext}
        disabled={enUltima}
        aria-label="Página siguiente"
      >
        Siguiente
      </button>

      {/* Accesos directos a las dos secciones del sistema */}
      <ul className="book-nav__jump">
        {[
          { texto: "Identificar", destino: 1 },
          { texto: "Jugar", destino: 3 },
        ].map((salto) => (
          <li key={salto.destino}>
            <button
              type="button"
              className="jump-btn"
              onClick={() => onGo(salto.destino)}
              aria-current={page === salto.destino ? "page" : undefined}
            >
              {salto.texto}
            </button>
          </li>
        ))}
      </ul>
    </nav>
  )
}
