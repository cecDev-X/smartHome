import type { ExecutionResult } from '../types/compiler'

interface ExecutionResultsProps {
  results: ExecutionResult[]
  ir: Array<Record<string, unknown>>
}

export function ExecutionResults({ results, ir }: ExecutionResultsProps) {
  if (results.length === 0) return null

  return (
    <section className="panel execution-panel" aria-labelledby="execution-title">
      <div className="result-heading">
        <h2 id="execution-title">Resultado de ejecución</h2>
        <span>{results.length} resultado(s)</span>
      </div>
      <ol className="execution-list">
        {results.map((result, index) => (
          <li key={`${result.command}-${result.device ?? 'all'}-${index}`}>
            <span className="execution-check">✓</span>
            <div>
              <strong>{result.command}</strong>
              <p>{result.message}</p>
            </div>
          </li>
        ))}
      </ol>
      <details className="ir-details">
        <summary>Ver código intermedio generado</summary>
        <pre><code>{JSON.stringify(ir, null, 2)}</code></pre>
      </details>
    </section>
  )
}
