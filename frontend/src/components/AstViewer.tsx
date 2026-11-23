import type { AstNode } from '../types/compiler'

interface AstViewerProps {
  ast: AstNode | null
}

export function AstViewer({ ast }: AstViewerProps) {
  return (
    <section className="panel result-panel" aria-labelledby="ast-title">
      <div className="result-heading">
        <h2 id="ast-title">Árbol de sintaxis abstracta</h2>
        <span>JSON</span>
      </div>
      {ast ? (
        <pre className="ast-viewer">
          <code>{JSON.stringify(ast, null, 2)}</code>
        </pre>
      ) : (
        <div className="ast-empty">
          <span>{'{ }'}</span>
          <p>El AST aparecerá después de un análisis correcto.</p>
        </div>
      )}
    </section>
  )
}
