interface InstructionConsoleProps {
  source: string
  loadingAction: 'analyze' | 'execute' | null
  onSourceChange: (source: string) => void
  onAnalyze: () => void
  onExecute: () => void
}

export function InstructionConsole({
  source,
  loadingAction,
  onSourceChange,
  onAnalyze,
  onExecute,
}: InstructionConsoleProps) {
  return (
    <section className="panel console-panel" aria-labelledby="console-title">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Lenguaje SmartHome</p>
          <h2 id="console-title">Consola de instrucciones</h2>
        </div>
        <span className="phase-badge">Sprint 2 · Persistencia activa</span>
      </div>

      <label className="editor-label" htmlFor="source-editor">
        Programa fuente
      </label>
      <textarea
        id="source-editor"
        className="source-editor"
        value={source}
        onChange={(event) => onSourceChange(event.target.value)}
        spellCheck={false}
        rows={9}
        placeholder={'ENCENDER luz_sala\nSI temperatura > 30 ENTONCES ENCENDER ventilador1'}
      />
      <div className="console-footer">
        <p>Una instrucción por línea. Se permiten líneas vacías.</p>
        <div className="console-actions">
          <button className="secondary-button" type="button" onClick={onAnalyze} disabled={loadingAction !== null}>
            {loadingAction === 'analyze' ? 'Analizando…' : 'Analizar'}
          </button>
          <button className="primary-button" type="button" onClick={onExecute} disabled={loadingAction !== null}>
            {loadingAction === 'execute' ? 'Ejecutando…' : 'Ejecutar'}
          </button>
        </div>
      </div>
    </section>
  )
}
