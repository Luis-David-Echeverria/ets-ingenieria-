// Zona para subir y previsualizar una imagen (operable con raton y con teclado)

import { useRef, useState } from "react"
import { motion } from "motion/react"
import AnimalIcon from "./AnimalIcon.jsx"
import "./ImageDropzone.css"

// Tamano maximo aceptado en el cliente (10 MB)
const MAX_BYTES = 10 * 1024 * 1024

export default function ImageDropzone({ onSelect, preview }) {
  const inputRef = useRef(null)
  const [dragging, setDragging] = useState(false)
  const [error, setError] = useState(null)

  // Validar el archivo elegido antes de entregarlo
  function handleFile(file) {
    if (!file) return
    if (!file.type.startsWith("image/")) {
      setError("Eso no es una foto, elige una imagen")
      return
    }
    if (file.size > MAX_BYTES) {
      setError("La foto es muy grande (máximo 10 MB)")
      return
    }
    setError(null)
    onSelect(file)
  }

  function abrirSelector() {
    inputRef.current.click()
  }

  // Enter y Espacio deben activar la zona igual que un boton (WCAG 2.1.1)
  function handleKeyDown(e) {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault()
      abrirSelector()
    }
  }

  function handleDrop(e) {
    e.preventDefault()
    setDragging(false)
    handleFile(e.dataTransfer.files[0])
  }

  return (
    <motion.div
      className={`dropzone ${dragging ? "dropzone--active" : ""}`}
      role="button"
      tabIndex={0}
      aria-label={
        preview
          ? "Foto elegida. Activa para elegir otra foto de un animal"
          : "Elegir una foto de un animal desde tu dispositivo"
      }
      onClick={abrirSelector}
      onKeyDown={handleKeyDown}
      onDragOver={(e) => {
        e.preventDefault()
        setDragging(true)
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
      whileHover={{ scale: 1.01 }}
    >
      {preview ? (
        <img className="dropzone__preview" src={preview} alt="Foto que elegiste" />
      ) : (
        <div className="dropzone__hint">
          <AnimalIcon src="/camera-svgrepo-com.svg" name="" size={70} />
          <p>Toca aquí para elegir una foto</p>
          {/* Los errores se anuncian de inmediato a lectores de pantalla */}
          <small className={error ? "dropzone__error" : ""} role={error ? "alert" : undefined}>
            {error || "o arrástrala hasta el libro"}
          </small>
        </div>
      )}
      {/* Fuera del recorrido de tabulacion: la zona completa ya es el control */}
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        className="sr-only"
        tabIndex={-1}
        aria-hidden="true"
        onChange={(e) => handleFile(e.target.files[0])}
      />
    </motion.div>
  )
}
