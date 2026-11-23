import type { CompilerError } from '../types/compiler'

interface AnalysisStatusProps {
  ok: boolean | null
  errors: CompilerError[]
  transportError: string | null
  successMessage?: string
}

export function AnalysisStatus({ ok, errors, transportError, successMessage }: AnalysisStatusProps) {
  if (transportError) {
    return (
      <section className="status-card status-error" role="alert">
        <span className="status-icon">!</span>
        <div>
          <strong>No se pudo conectar con el backend</strong>
          <p>{transportError}</p>
        </div>
      </section>
    )
  }

  if (ok === null) {
    return (
      <section className="status-card status-idle">
        <span className="status-icon">›</span>
        <div>
          <strong>Listo para analizar</strong>
          <p>Escribe un programa y envíalo al analizador.</p>
        </div>
      </section>
    )
  }

  if (ok) {
    return (
      <section className="status-card status-success" role="status">
        <span className="status-icon">✓</span>
        <div>
          <strong>Análisis completado correctamente</strong>
          <p>{successMessage ?? 'El programa cumple las reglas léxicas y sintácticas.'}</p>
        </div>
      </section>
    )
  }

  return (
    <section className="status-card status-error" role="alert">
      <span className="status-icon">!</span>
      <div className="error-content">
        <strong>Se detectaron {errors.length} errores de compilación</strong>
        <ul className="error-list">
          {errors.map((error, index) => (
            <li key={`${error.code}-${error.line}-${error.column}-${index}`}>
              <span className="error-category">{error.category}</span>
              <span>{error.message}</span>
              <code>
                Línea {error.line}, columna {error.column}
              </code>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
