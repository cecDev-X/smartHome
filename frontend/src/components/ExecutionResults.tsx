import type { ExecutionResult } from '../types/compiler'

interface ExecutionResultsProps {
  results: ExecutionResult[]
  ir: Array<Record<string, unknown>>
  optimizedIr: Array<Record<string, unknown>>
}

export function ExecutionResults({ results, ir, optimizedIr }: ExecutionResultsProps) {
  if (results.length === 0) return null

  return (
    <section className="panel execution-panel" aria-labelledby="execution-title">
      <div className="result-heading">
        <h2 id="execution-title">Resultado de ejecucion</h2>
        <span>{results.length} resultado(s)</span>
      </div>
      <ol className="execution-list">
        {results.map((result, index) => (
          <li key={`${result.command}-${result.device ?? 'all'}-${index}`}>
            <span className="execution-check">OK</span>
            <div>
              <strong>{result.command}</strong>
              <p>{result.message}</p>
            </div>
          </li>
        ))}
      </ol>
      <details className="ir-details">
        <summary>Ver codigo intermedio original</summary>
        <pre><code>{JSON.stringify(ir, null, 2)}</code></pre>
      </details>
      <details className="ir-details">
        <summary>Ver codigo intermedio optimizado</summary>
        <pre><code>{JSON.stringify(optimizedIr, null, 2)}</code></pre>
      </details>
    </section>
  )
}